#!/usr/bin/env python
"""Run NC-E1 count-ceiling audit for the Neurocomputing manuscript.

The audit intentionally forbids temporal inputs: every model sees only
per-feature event/spike counts summed over time. Configuration selection is by
validation accuracy; test accuracy is summarized only after that selection.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import random
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

from tempobench.data.shd_classic import load_shd_dense_cache, stratified_train_val_indices
from tempobench.data.temporal_speech import load_temporal_speech_arrays, split_indices
from tempobench.data.transforms import (
    rate_preserving_circular_time_jitter,
    rate_preserving_time_shuffle,
    time_reverse,
)


try:
    from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
    from sklearn.linear_model import LogisticRegression, RidgeClassifier
    from sklearn.metrics import accuracy_score, balanced_accuracy_score
    from sklearn.svm import LinearSVC

    SKLEARN_AVAILABLE = True
except Exception:
    SKLEARN_AVAILABLE = False


DEFAULT_RUN_ROOT = Path("runs/neuro_count_ceiling")


@dataclass(frozen=True)
class DatasetSpec:
    key: str
    label: str
    domain: str
    kind: str
    path: str
    temporal_reference: str
    temporal_clean: float
    val_ratio: float = 0.15


DATASETS = {
    "temporal_shd": DatasetSpec(
        key="temporal_shd",
        label="Temporal-SHD",
        domain="speech",
        kind="temporal_speech",
        path="datasets/raw/temporal-shd/shd_norm.mat",
        temporal_reference="RecurrentLIFSNN h512/30ep",
        temporal_clean=0.4758,
    ),
    "ssc": DatasetSpec(
        key="ssc",
        label="SSC",
        domain="speech",
        kind="temporal_speech",
        path="datasets/raw/temporal-shd/ssc_norm.h5",
        temporal_reference="RecurrentLIFSNN h256/20ep",
        temporal_clean=0.2459,
    ),
    "classic_shd": DatasetSpec(
        key="classic_shd",
        label="Classic SHD",
        domain="speech",
        kind="npz_train_test",
        path="datasets/processed/shd_classic/shd_classic_t100.npz",
        temporal_reference="RecurrentLIFSNN h512",
        temporal_clean=0.7666,
    ),
    "dvsgesture_t20_binary": DatasetSpec(
        key="dvsgesture_t20_binary",
        label="DVS-Gesture binary T20/s4",
        domain="event vision",
        kind="npz_train_test",
        path="datasets/processed/dvsgesture/dvsgesture_t20_s4_full_binary.npz",
        temporal_reference="RecurrentLIFSNN h512",
        temporal_clean=0.6932,
    ),
}


FEATURE_TRANSFORMS = ("raw", "log1p", "zscore", "l1", "l2")


@dataclass(frozen=True)
class CountSplit:
    x_train: np.ndarray
    y_train: np.ndarray
    x_val: np.ndarray
    y_val: np.ndarray
    x_test: np.ndarray
    y_test: np.ndarray
    raw_sample_time_first: torch.Tensor
    num_features: int
    time_steps: int
    num_classes: int
    train_size: int
    val_size: int
    test_size: int


class FeedForwardCountNet(nn.Module):
    def __init__(
        self,
        input_dim: int,
        num_classes: int,
        hidden_layers: tuple[int, ...],
        *,
        dropout: float = 0.0,
        layer_norm: bool = False,
    ) -> None:
        super().__init__()
        layers: list[nn.Module] = []
        prev = input_dim
        for width in hidden_layers:
            layers.append(nn.Linear(prev, width))
            if layer_norm:
                layers.append(nn.LayerNorm(width))
            layers.append(nn.ReLU())
            if dropout > 0:
                layers.append(nn.Dropout(dropout))
            prev = width
        layers.append(nn.Linear(prev, num_classes))
        self.net = nn.Sequential(*layers)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


class ResidualCountNet(nn.Module):
    def __init__(
        self,
        input_dim: int,
        num_classes: int,
        *,
        width: int = 1024,
        blocks: int = 4,
        dropout: float = 0.0,
        layer_norm: bool = True,
    ) -> None:
        super().__init__()
        self.input = nn.Linear(input_dim, width)
        self.blocks = nn.ModuleList(
            [
                nn.Sequential(
                    nn.LayerNorm(width) if layer_norm else nn.Identity(),
                    nn.ReLU(),
                    nn.Dropout(dropout) if dropout > 0 else nn.Identity(),
                    nn.Linear(width, width),
                )
                for _ in range(blocks)
            ]
        )
        self.output = nn.Linear(width, num_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = self.input(x)
        for block in self.blocks:
            h = h + block(h)
        return self.output(torch.relu(h))


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def stable_json(obj: object) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=True)


def jsonable_args(args: argparse.Namespace) -> dict[str, object]:
    out: dict[str, object] = {}
    for key, value in vars(args).items():
        out[key] = str(value) if isinstance(value, Path) else value
    return out


def parse_csv_list(value: str) -> list[str]:
    return [part.strip() for part in value.split(",") if part.strip()]


def ensure_path(path: str | Path, *, fallback: str | None = None) -> Path:
    p = Path(path)
    if p.exists():
        return p
    if fallback is not None and Path(fallback).exists():
        return Path(fallback)
    raise FileNotFoundError(f"Missing dataset path: {p}")


def load_count_split(spec: DatasetSpec, seed: int) -> CountSplit:
    if spec.kind == "temporal_speech":
        path = ensure_path(spec.path)
        x, y = load_temporal_speech_arrays(path)
        splits = split_indices(len(y), 0.60, 0.15, 0.15)
        train_idx, val_idx, test_idx = splits["train"], splits["val"], splits["test"]
        return make_count_split_from_arrays(x, y, train_idx, val_idx, test_idx)

    if spec.kind == "npz_train_test":
        fallback = None
        if spec.key == "dvsgesture_t20_binary":
            fallback = "datasets/processed/dvsgesture/dvsgesture_t20_s4_full.npz"
        path = ensure_path(spec.path, fallback=fallback)
        x_train_all, y_train_all, x_test, y_test = load_shd_dense_cache(path)
        train_idx, val_idx = stratified_train_val_indices(y_train_all, val_ratio=spec.val_ratio, seed=seed)
        x_all = np.concatenate([x_train_all, x_test], axis=0)
        y_all = np.concatenate([y_train_all, y_test], axis=0)
        test_idx = np.arange(len(y_train_all), len(y_train_all) + len(y_test))
        return make_count_split_from_arrays(x_all, y_all, train_idx, val_idx, test_idx)

    raise ValueError(f"Unknown dataset kind: {spec.kind}")


def make_count_split_from_arrays(
    x: np.ndarray,
    y: np.ndarray,
    train_idx: np.ndarray,
    val_idx: np.ndarray,
    test_idx: np.ndarray,
) -> CountSplit:
    if x.ndim != 3:
        raise ValueError(f"Expected dense array [N,F,T], got {x.shape}")
    counts = x.astype(np.float32, copy=False).sum(axis=2)
    y = y.astype(np.int64, copy=False).reshape(-1)
    sample_n = min(32, x.shape[0])
    raw_sample = torch.as_tensor(x[:sample_n], dtype=torch.float32).transpose(1, 2).contiguous()
    num_classes = int(max(y.max(), 0)) + 1
    return CountSplit(
        x_train=counts[train_idx].astype(np.float32, copy=False),
        y_train=y[train_idx],
        x_val=counts[val_idx].astype(np.float32, copy=False),
        y_val=y[val_idx],
        x_test=counts[test_idx].astype(np.float32, copy=False),
        y_test=y[test_idx],
        raw_sample_time_first=raw_sample,
        num_features=int(x.shape[1]),
        time_steps=int(x.shape[2]),
        num_classes=num_classes,
        train_size=int(len(train_idx)),
        val_size=int(len(val_idx)),
        test_size=int(len(test_idx)),
    )


def feature_independent_shuffle(spikes: torch.Tensor, generator: torch.Generator) -> torch.Tensor:
    """Shuffle time independently for each feature and sample; counts stay fixed."""

    out = torch.empty_like(spikes)
    batch, time_steps, features = spikes.shape
    for b in range(batch):
        for f in range(features):
            perm = torch.randperm(time_steps, generator=generator, device=spikes.device)
            out[b, :, f] = spikes[b, perm, f]
    return out


def invariance_check(split: CountSplit, seed: int) -> dict[str, object]:
    spikes = split.raw_sample_time_first
    base = spikes.sum(dim=1)
    generator = torch.Generator(device=spikes.device).manual_seed(seed + 404)
    checks: dict[str, object] = {}
    transforms = {
        "time_reverse": time_reverse(spikes),
        "global_time_shuffle": rate_preserving_time_shuffle(spikes, generator=generator),
        "feature_independent_shuffle": feature_independent_shuffle(spikes, generator=generator),
        "circular_jitter_4": rate_preserving_circular_time_jitter(spikes, max_shift=4, generator=generator),
    }
    for name, transformed in transforms.items():
        diff = (transformed.sum(dim=1) - base).abs()
        checks[name] = {
            "passed": bool(torch.equal(transformed.sum(dim=1), base)),
            "max_abs_count_diff": float(diff.max().item()),
        }
    return checks


def transform_counts(
    x_train: np.ndarray,
    x_val: np.ndarray,
    x_test: np.ndarray,
    transform: str,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if transform == "raw":
        return x_train.copy(), x_val.copy(), x_test.copy()
    if transform == "log1p":
        return np.log1p(x_train), np.log1p(x_val), np.log1p(x_test)
    if transform == "zscore":
        mean = x_train.mean(axis=0, keepdims=True)
        std = x_train.std(axis=0, keepdims=True)
        std = np.where(std < 1e-6, 1.0, std)
        return (x_train - mean) / std, (x_val - mean) / std, (x_test - mean) / std
    if transform in {"l1", "l2"}:
        ord_value = 1 if transform == "l1" else 2
        return tuple(normalize_rows(x, ord_value) for x in (x_train, x_val, x_test))  # type: ignore[return-value]
    raise ValueError(f"Unknown feature transform: {transform}")


def normalize_rows(x: np.ndarray, ord_value: int) -> np.ndarray:
    norm = np.linalg.norm(x, ord=ord_value, axis=1, keepdims=True)
    norm = np.where(norm < 1e-6, 1.0, norm)
    return (x / norm).astype(np.float32, copy=False)


def accuracy_np(pred: np.ndarray, target: np.ndarray) -> float:
    return float((pred.reshape(-1) == target.reshape(-1)).mean())


def balanced_accuracy_np(pred: np.ndarray, target: np.ndarray, num_classes: int) -> float:
    scores = []
    for cls in range(num_classes):
        mask = target == cls
        if mask.any():
            scores.append(float((pred[mask] == cls).mean()))
    return float(np.mean(scores)) if scores else 0.0


def classical_models(seed: int) -> dict[str, object]:
    if not SKLEARN_AVAILABLE:
        return {}
    return {
        "ridge": RidgeClassifier(),
        "logreg": LogisticRegression(max_iter=1000, n_jobs=4),
        "linear_svc": LinearSVC(max_iter=5000, dual="auto", random_state=seed),
        "hist_gradient_boosting": HistGradientBoostingClassifier(max_iter=120, random_state=seed),
        "random_forest": RandomForestClassifier(n_estimators=220, n_jobs=4, random_state=seed),
    }


def run_classical_decoders(
    spec: DatasetSpec,
    split: CountSplit,
    seed: int,
    output_root: Path,
    records: list[dict[str, object]],
    transforms: Iterable[str],
) -> None:
    if not SKLEARN_AVAILABLE:
        records.append(
            base_record(spec, split, "classical", "sklearn_unavailable", "none", seed)
            | {"status": "SKIPPED", "reason": "scikit-learn is not installed"}
        )
        return

    for transform in transforms:
        x_train, x_val, x_test = transform_counts(split.x_train, split.x_val, split.x_test, transform)
        for model_name, model in classical_models(seed).items():
            start = time.time()
            status = "DONE"
            reason = ""
            try:
                model.fit(x_train, split.y_train)
                val_pred = model.predict(x_val)
                test_pred = model.predict(x_test)
                val_acc = float(accuracy_score(split.y_val, val_pred))
                test_acc = float(accuracy_score(split.y_test, test_pred))
                bal_acc = float(balanced_accuracy_score(split.y_test, test_pred))
            except Exception as exc:
                status = "FAILED"
                reason = repr(exc)
                val_acc = test_acc = bal_acc = 0.0
            elapsed = time.time() - start
            record = base_record(spec, split, "classical", model_name, transform, seed)
            record.update(
                {
                    "status": status,
                    "reason": reason,
                    "val_accuracy": val_acc,
                    "test_accuracy": test_acc,
                    "balanced_accuracy": bal_acc,
                    "num_parameters": 0,
                    "train_seconds": elapsed,
                    "artifact_path": str(output_root),
                }
            )
            records.append(record)
            append_jsonl(output_root / "records.jsonl", record)


def neural_configs() -> list[dict[str, object]]:
    return [
        {"name": "compact_2x1024", "arch": "ff", "layers": (1024, 1024), "dropout": 0.0, "layer_norm": False, "weight_decay": 1e-4},
        {"name": "compact_2x1024_ln", "arch": "ff", "layers": (1024, 1024), "dropout": 0.05, "layer_norm": True, "weight_decay": 1e-4},
        {"name": "wide_2x2048", "arch": "ff", "layers": (2048, 2048), "dropout": 0.0, "layer_norm": False, "weight_decay": 1e-4},
        {"name": "residual_4x1024", "arch": "res", "width": 1024, "blocks": 4, "dropout": 0.05, "layer_norm": True, "weight_decay": 1e-4},
    ]


def build_neural_model(config: dict[str, object], input_dim: int, num_classes: int) -> nn.Module:
    if config["arch"] == "res":
        return ResidualCountNet(
            input_dim,
            num_classes,
            width=int(config["width"]),
            blocks=int(config["blocks"]),
            dropout=float(config["dropout"]),
            layer_norm=bool(config["layer_norm"]),
        )
    return FeedForwardCountNet(
        input_dim,
        num_classes,
        tuple(int(v) for v in config["layers"]),  # type: ignore[arg-type]
        dropout=float(config["dropout"]),
        layer_norm=bool(config["layer_norm"]),
    )


def train_neural_decoder(
    spec: DatasetSpec,
    split: CountSplit,
    *,
    config: dict[str, object],
    transform: str,
    seed: int,
    epochs: int,
    batch_size: int,
    lr: float,
    device: torch.device,
    output_root: Path,
    phase: str,
) -> dict[str, object]:
    set_seed(seed)
    x_train, x_val, x_test = transform_counts(split.x_train, split.x_val, split.x_test, transform)
    train_ds = TensorDataset(torch.as_tensor(x_train, dtype=torch.float32), torch.as_tensor(split.y_train, dtype=torch.long))
    val_x = torch.as_tensor(x_val, dtype=torch.float32, device=device)
    val_y = torch.as_tensor(split.y_val, dtype=torch.long, device=device)
    test_x = torch.as_tensor(x_test, dtype=torch.float32, device=device)
    test_y = torch.as_tensor(split.y_test, dtype=torch.long, device=device)
    loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, drop_last=False, num_workers=0)
    model = build_neural_model(config, split.num_features, split.num_classes).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=float(config["weight_decay"]))
    criterion = nn.CrossEntropyLoss()
    best_state: dict[str, torch.Tensor] | None = None
    best_val = -1.0
    best_epoch = -1
    first_loss = None
    final_loss = None
    start = time.time()
    for epoch in range(epochs):
        model.train()
        for xb, yb in loader:
            xb = xb.to(device, non_blocking=True)
            yb = yb.to(device, non_blocking=True)
            logits = model(xb)
            loss = criterion(logits, yb)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
            if first_loss is None:
                first_loss = float(loss.detach().cpu())
            final_loss = float(loss.detach().cpu())
        val_acc = evaluate_tensor_model(model, val_x, val_y, batch_size=batch_size)
        if val_acc > best_val:
            best_val = val_acc
            best_epoch = epoch
            best_state = {key: value.detach().cpu().clone() for key, value in model.state_dict().items()}
    if best_state is not None:
        model.load_state_dict(best_state)
        model.to(device)
    val_pred = predict_tensor_model(model, val_x, batch_size=batch_size)
    test_pred = predict_tensor_model(model, test_x, batch_size=batch_size)
    val_pred_np = val_pred.cpu().numpy()
    test_pred_np = test_pred.cpu().numpy()
    record = base_record(spec, split, "neural", str(config["name"]), transform, seed)
    record.update(
        {
            "status": "DONE",
            "phase": phase,
            "config_json": stable_json(config),
            "epochs": epochs,
            "best_epoch": best_epoch,
            "first_loss": float(first_loss if first_loss is not None else 0.0),
            "final_loss": float(final_loss if final_loss is not None else 0.0),
            "val_accuracy": accuracy_np(val_pred_np, split.y_val),
            "test_accuracy": accuracy_np(test_pred_np, split.y_test),
            "balanced_accuracy": balanced_accuracy_np(test_pred_np, split.y_test, split.num_classes),
            "num_parameters": count_parameters(model),
            "train_seconds": time.time() - start,
            "artifact_path": str(output_root),
        }
    )
    append_jsonl(output_root / "records.jsonl", record)
    return record


@torch.no_grad()
def evaluate_tensor_model(model: nn.Module, x: torch.Tensor, y: torch.Tensor, batch_size: int) -> float:
    pred = predict_tensor_model(model, x, batch_size=batch_size)
    return float((pred == y).float().mean().cpu())


@torch.no_grad()
def predict_tensor_model(model: nn.Module, x: torch.Tensor, batch_size: int) -> torch.Tensor:
    model.eval()
    preds = []
    for start in range(0, x.shape[0], batch_size):
        logits = model(x[start : start + batch_size])
        preds.append(logits.argmax(dim=-1))
    return torch.cat(preds, dim=0)


def count_parameters(model: nn.Module) -> int:
    return int(sum(p.numel() for p in model.parameters() if p.requires_grad))


def base_record(
    spec: DatasetSpec,
    split: CountSplit,
    family: str,
    model_name: str,
    transform: str,
    seed: int,
) -> dict[str, object]:
    chance = 1.0 / split.num_classes
    return {
        "experiment_id": "NC-E1",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "dataset": spec.key,
        "dataset_label": spec.label,
        "domain": spec.domain,
        "data_path": spec.path,
        "model_family": family,
        "model": model_name,
        "count_transform": transform,
        "seed": seed,
        "chance": chance,
        "temporal_reference": spec.temporal_reference,
        "temporal_clean": spec.temporal_clean,
        "num_classes": split.num_classes,
        "num_features": split.num_features,
        "time_steps": split.time_steps,
        "train_size": split.train_size,
        "val_size": split.val_size,
        "test_size": split.test_size,
    }


def append_jsonl(path: Path, record: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fields = sorted({key for row in rows for key in row.keys()})
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def mean_std_ci(values: list[float]) -> tuple[float, float, float]:
    if not values:
        return 0.0, 0.0, 0.0
    mean = float(np.mean(values))
    std = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
    ci = 1.96 * std / math.sqrt(len(values)) if len(values) > 1 else 0.0
    return mean, std, ci


def summarize(records: list[dict[str, object]], output_root: Path) -> list[dict[str, object]]:
    usable = [r for r in records if r.get("status") == "DONE"]
    groups: dict[tuple[str, str, str, str, str], list[dict[str, object]]] = {}
    for row in usable:
        key = (
            str(row["dataset"]),
            str(row.get("phase", "classical")),
            str(row["model_family"]),
            str(row["model"]),
            str(row["count_transform"]),
        )
        groups.setdefault(key, []).append(row)
    summaries: list[dict[str, object]] = []
    for (dataset, phase, family, model, transform), group in groups.items():
        val = [float(r["val_accuracy"]) for r in group]
        test = [float(r["test_accuracy"]) for r in group]
        bal = [float(r["balanced_accuracy"]) for r in group]
        first = group[0]
        test_mean, test_std, test_ci = mean_std_ci(test)
        val_mean, val_std, val_ci = mean_std_ci(val)
        bal_mean, bal_std, bal_ci = mean_std_ci(bal)
        chance = float(first["chance"])
        temporal_clean = float(first["temporal_clean"])
        denom = max(temporal_clean - chance, 1e-8)
        summaries.append(
            {
                "dataset": dataset,
                "dataset_label": first["dataset_label"],
                "phase": phase,
                "model_family": family,
                "model": model,
                "count_transform": transform,
                "n": len(group),
                "chance": chance,
                "temporal_reference": first["temporal_reference"],
                "temporal_clean": temporal_clean,
                "val_accuracy_mean": val_mean,
                "val_accuracy_std": val_std,
                "val_accuracy_ci95": val_ci,
                "test_accuracy_mean": test_mean,
                "test_accuracy_std": test_std,
                "test_accuracy_ci95": test_ci,
                "balanced_accuracy_mean": bal_mean,
                "balanced_accuracy_std": bal_std,
                "balanced_accuracy_ci95": bal_ci,
                "r_count": (test_mean - chance) / denom,
                "num_parameters": int(max(float(r.get("num_parameters", 0)) for r in group)),
                "total_train_seconds": float(sum(float(r.get("train_seconds", 0.0)) for r in group)),
            }
        )
    summaries.sort(key=lambda r: (str(r["dataset"]), -float(r["val_accuracy_mean"]), str(r["model"])))
    write_csv(output_root / "summary_by_config.csv", summaries)
    write_markdown_summary(output_root / "count_ceiling_audit_summary.md", summaries)
    return summaries


def write_markdown_summary(path: Path, summaries: list[dict[str, object]]) -> None:
    best_by_dataset: dict[str, dict[str, object]] = {}
    non_pilot = [row for row in summaries if str(row.get("phase", "")) != "pilot"]
    candidate_rows = non_pilot or summaries
    for row in candidate_rows:
        dataset = str(row["dataset"])
        if dataset not in best_by_dataset or float(row["val_accuracy_mean"]) > float(best_by_dataset[dataset]["val_accuracy_mean"]):
            best_by_dataset[dataset] = row

    lines = [
        "# NC-E1 Count-Ceiling Audit Summary",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        "Selection rule: best configuration per dataset is selected by validation accuracy only.",
        "",
        "## Validation-Selected Count Ceilings",
        "",
        "| Dataset | Model | Transform | n | Chance | Temporal clean | Val acc | Test acc | Balanced acc | R_count | Manuscript action |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for dataset in sorted(best_by_dataset):
        row = best_by_dataset[dataset]
        action = manuscript_action(float(row["r_count"]))
        lines.append(
            "| "
            + " | ".join(
                [
                    str(row["dataset_label"]),
                    f"{row['model_family']}/{row['model']}",
                    str(row["count_transform"]),
                    str(row["n"]),
                    f"{float(row['chance']):.4f}",
                    f"{float(row['temporal_clean']):.4f}",
                    fmt_ci(row, "val_accuracy"),
                    fmt_ci(row, "test_accuracy"),
                    fmt_ci(row, "balanced_accuracy"),
                    f"{float(row['r_count']):.3f}",
                    action,
                ]
            )
            + " |"
        )
    lines.extend(
        [
            "",
            "## All Configurations",
            "",
            "| Dataset | Phase | Family | Model | Transform | n | Val acc | Test acc | R_count |",
            "|---|---|---|---|---:|---:|---:|---:|---:|",
        ]
    )
    for row in summaries:
        lines.append(
            "| "
            + " | ".join(
                [
                    str(row["dataset_label"]),
                    str(row["phase"]),
                    str(row["model_family"]),
                    str(row["model"]),
                    str(row["count_transform"]),
                    str(row["n"]),
                    fmt_ci(row, "val_accuracy"),
                    fmt_ci(row, "test_accuracy"),
                    f"{float(row['r_count']):.3f}",
                ]
            )
            + " |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def fmt_ci(row: dict[str, object], metric: str) -> str:
    mean = float(row[f"{metric}_mean"])
    ci = float(row[f"{metric}_ci95"])
    if int(row["n"]) <= 1:
        return f"{mean:.4f}"
    return f"{mean:.4f} +/- {ci:.4f}"


def manuscript_action(r_count: float) -> str:
    if r_count <= 0.10:
        return "green: timing-dominant language allowed"
    if r_count <= 0.25:
        return "yellow: use count-limited timing-sensitive"
    return "red: rewrite regime label"


def run_dataset(
    spec: DatasetSpec,
    args: argparse.Namespace,
    output_root: Path,
    device: torch.device,
    records: list[dict[str, object]],
) -> None:
    dataset_root = output_root / spec.key
    dataset_root.mkdir(parents=True, exist_ok=True)
    split0 = load_count_split(spec, seed=0)
    inv = invariance_check(split0, seed=0)
    (dataset_root / "count_invariance_check.json").write_text(json.dumps(inv, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if not all(bool(v["passed"]) for v in inv.values()):  # type: ignore[index]
        raise RuntimeError(f"Count invariance failed for {spec.key}: {inv}")

    if args.run_classical:
        run_classical_decoders(spec, split0, seed=0, output_root=output_root, records=records, transforms=FEATURE_TRANSFORMS)

    if not args.run_neural:
        return

    configs = neural_configs()
    pilot_records: list[dict[str, object]] = []
    pilot_transforms = parse_csv_list(args.neural_transforms)
    for config in configs:
        for transform in pilot_transforms:
            record = train_neural_decoder(
                spec,
                split0,
                config=config,
                transform=transform,
                seed=args.pilot_seed,
                epochs=args.epochs_pilot,
                batch_size=args.batch_size,
                lr=args.lr,
                device=device,
                output_root=output_root,
                phase="pilot",
            )
            records.append(record)
            pilot_records.append(record)
            print(
                f"[PILOT] {spec.key} {config['name']} {transform} "
                f"val={record['val_accuracy']:.4f} test={record['test_accuracy']:.4f}",
                flush=True,
            )

    top = sorted(pilot_records, key=lambda r: float(r["val_accuracy"]), reverse=True)[: args.top_k]
    selected = [
        (json.loads(str(row["config_json"])), str(row["count_transform"]))
        for row in top
    ]
    (dataset_root / "formal_selected_configs.json").write_text(json.dumps(selected, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for config, transform in selected:
        for seed in parse_seeds(args.formal_seeds):
            split = load_count_split(spec, seed=seed)
            record = train_neural_decoder(
                spec,
                split,
                config=config,
                transform=transform,
                seed=seed,
                epochs=args.epochs_formal,
                batch_size=args.batch_size,
                lr=args.lr,
                device=device,
                output_root=output_root,
                phase="formal",
            )
            records.append(record)
            print(
                f"[FORMAL] {spec.key} {config['name']} {transform} seed={seed} "
                f"val={record['val_accuracy']:.4f} test={record['test_accuracy']:.4f}",
                flush=True,
            )


def parse_seeds(raw: str) -> list[int]:
    return [int(part.strip()) for part in raw.split(",") if part.strip()]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, default=DEFAULT_RUN_ROOT)
    parser.add_argument("--datasets", default="temporal_shd,ssc,classic_shd,dvsgesture_t20_binary")
    parser.add_argument("--run-classical", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--run-neural", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--neural-transforms", default="raw,log1p,zscore,l2")
    parser.add_argument("--pilot-seed", type=int, default=0)
    parser.add_argument("--formal-seeds", default="0,1,2,3,4,5,6,7")
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument("--epochs-pilot", type=int, default=35)
    parser.add_argument("--epochs-formal", type=int, default=50)
    parser.add_argument("--batch-size", type=int, default=512)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    output_root = args.output_root
    output_root.mkdir(parents=True, exist_ok=True)
    meta = {
        "script": __file__,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "argv": jsonable_args(args),
        "sklearn_available": SKLEARN_AVAILABLE,
        "cuda_available": torch.cuda.is_available(),
        "host": os.uname().nodename,
    }
    (output_root / "run_meta.json").write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    datasets = parse_csv_list(args.datasets)
    unknown = [key for key in datasets if key not in DATASETS]
    if unknown:
        raise ValueError(f"Unknown datasets: {unknown}")
    device = torch.device(args.device if torch.cuda.is_available() and args.device.startswith("cuda") else "cpu")
    if device.type == "cuda":
        torch.set_float32_matmul_precision("high")
    print(f"[START] output_root={output_root} device={device} sklearn={SKLEARN_AVAILABLE}", flush=True)
    if args.dry_run:
        for key in datasets:
            print(f"[DRY_RUN] {key}: {DATASETS[key]}", flush=True)
        return 0

    records: list[dict[str, object]] = []
    records_path = output_root / "records.jsonl"
    if records_path.exists():
        records_path.unlink()
    start_all = time.time()
    for key in datasets:
        print(f"[DATASET] {key}", flush=True)
        run_dataset(DATASETS[key], args, output_root, device, records)
        summarize(records, output_root)
    summaries = summarize(records, output_root)
    write_csv(output_root / "records.csv", records)
    done = {
        "status": "DONE",
        "wall_seconds": int(time.time() - start_all),
        "num_records": len(records),
        "num_summaries": len(summaries),
    }
    (output_root / "done.json").write_text(json.dumps(done, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(done, indent=2, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
