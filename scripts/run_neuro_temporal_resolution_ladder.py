#!/usr/bin/env python
"""Run NC-E5 temporal-resolution ladder on Temporal-SHD and SSC.

Block-count models see coarse temporal envelopes:

    C_b(X) = sum_{t in block b} X_t

They are deliberately not full temporal models. The ladder estimates whether a
dataset needs fine temporal arrangement or whether a small number of coarse time
blocks explains most of the temporal-model accuracy.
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

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

from tempobench.data.temporal_speech import load_temporal_speech_arrays, split_indices


DEFAULT_RUN_ROOT = Path("runs/temporal_resolution_ladder")


@dataclass(frozen=True)
class DatasetSpec:
    key: str
    label: str
    path: str
    temporal_reference: str
    temporal_clean: float


DATASETS = {
    "temporal_shd": DatasetSpec(
        key="temporal_shd",
        label="Temporal-SHD",
        path="datasets/raw/temporal-shd/shd_norm.mat",
        temporal_reference="RecurrentLIFSNN h512/30ep",
        temporal_clean=0.4758,
    ),
    "ssc": DatasetSpec(
        key="ssc",
        label="SSC",
        path="datasets/raw/temporal-shd/ssc_norm.h5",
        temporal_reference="RecurrentLIFSNN h256/20ep",
        temporal_clean=0.2459,
    ),
}


class BlockCountMLP(nn.Module):
    def __init__(self, input_dim: int, num_classes: int, hidden_dim: int, dropout: float) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def block_count_features(x: np.ndarray, blocks: int) -> np.ndarray:
    """Return flattened block-count features from dense ``[N,F,T]`` tensors."""

    if x.ndim != 3:
        raise ValueError(f"Expected [N,F,T], got {x.shape}")
    n, features, time_steps = x.shape
    edges = np.linspace(0, time_steps, blocks + 1, dtype=np.int64)
    out = np.zeros((n, features, blocks), dtype=np.float32)
    for b in range(blocks):
        start, end = int(edges[b]), int(edges[b + 1])
        if end <= start:
            end = min(time_steps, start + 1)
        out[:, :, b] = x[:, :, start:end].astype(np.float32, copy=False).sum(axis=2)
    return out.reshape(n, features * blocks)


def zscore_fit_transform(
    x_train: np.ndarray,
    x_val: np.ndarray,
    x_test: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mean = x_train.mean(axis=0, keepdims=True)
    std = x_train.std(axis=0, keepdims=True)
    std = np.where(std < 1e-6, 1.0, std)
    return (
        ((x_train - mean) / std).astype(np.float32, copy=False),
        ((x_val - mean) / std).astype(np.float32, copy=False),
        ((x_test - mean) / std).astype(np.float32, copy=False),
    )


def load_dataset(spec: DatasetSpec, blocks: int) -> dict[str, np.ndarray | int]:
    x, y = load_temporal_speech_arrays(spec.path)
    splits = split_indices(len(y), 0.60, 0.15, 0.15)
    features = block_count_features(x, blocks)
    x_train, x_val, x_test = zscore_fit_transform(
        features[splits["train"]],
        features[splits["val"]],
        features[splits["test"]],
    )
    y = y.astype(np.int64, copy=False).reshape(-1)
    return {
        "x_train": x_train,
        "y_train": y[splits["train"]],
        "x_val": x_val,
        "y_val": y[splits["val"]],
        "x_test": x_test,
        "y_test": y[splits["test"]],
        "num_classes": int(y.max()) + 1,
        "num_input_features": int(features.shape[1]),
        "original_features": int(x.shape[1]),
        "time_steps": int(x.shape[2]),
        "train_size": int(len(splits["train"])),
        "val_size": int(len(splits["val"])),
        "test_size": int(len(splits["test"])),
    }


def train_one(
    spec: DatasetSpec,
    blocks: int,
    seed: int,
    args: argparse.Namespace,
    device: torch.device,
) -> dict[str, object]:
    set_seed(seed)
    data = load_dataset(spec, blocks)
    x_train = torch.as_tensor(data["x_train"], dtype=torch.float32)
    y_train = torch.as_tensor(data["y_train"], dtype=torch.long)
    x_val = torch.as_tensor(data["x_val"], dtype=torch.float32, device=device)
    y_val = torch.as_tensor(data["y_val"], dtype=torch.long, device=device)
    x_test = torch.as_tensor(data["x_test"], dtype=torch.float32, device=device)
    y_test = torch.as_tensor(data["y_test"], dtype=torch.long, device=device)
    loader = DataLoader(
        TensorDataset(x_train, y_train),
        batch_size=args.batch_size,
        shuffle=True,
        drop_last=False,
        num_workers=0,
    )
    hidden_dim = min(args.max_hidden_dim, max(args.min_hidden_dim, int(data["num_input_features"]) // 2))
    model = BlockCountMLP(int(data["num_input_features"]), int(data["num_classes"]), hidden_dim, args.dropout).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=args.weight_decay)
    criterion = nn.CrossEntropyLoss()
    best_state: dict[str, torch.Tensor] | None = None
    best_val = -1.0
    best_epoch = -1
    first_loss = None
    final_loss = None
    start_time = time.time()
    for epoch in range(args.epochs):
        model.train()
        for xb, yb in loader:
            xb = xb.to(device, non_blocking=True)
            yb = yb.to(device, non_blocking=True)
            loss = criterion(model(xb), yb)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
            if first_loss is None:
                first_loss = float(loss.detach().cpu())
            final_loss = float(loss.detach().cpu())
        val_acc = evaluate(model, x_val, y_val, args.batch_size)
        if val_acc > best_val:
            best_val = val_acc
            best_epoch = epoch
            best_state = {key: value.detach().cpu().clone() for key, value in model.state_dict().items()}
    if best_state is not None:
        model.load_state_dict(best_state)
        model.to(device)
    val_pred = predict(model, x_val, args.batch_size).cpu().numpy()
    test_pred = predict(model, x_test, args.batch_size).cpu().numpy()
    y_val_np = np.asarray(data["y_val"], dtype=np.int64)
    y_test_np = np.asarray(data["y_test"], dtype=np.int64)
    chance = 1.0 / int(data["num_classes"])
    denom = max(spec.temporal_clean - chance, 1e-8)
    test_accuracy = float((test_pred == y_test_np).mean())
    return {
        "experiment_id": "NC-E5",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "dataset": spec.key,
        "dataset_label": spec.label,
        "blocks": blocks,
        "seed": seed,
        "model": "BlockCountMLP",
        "hidden_dim": hidden_dim,
        "epochs": args.epochs,
        "best_epoch": best_epoch,
        "first_loss": float(first_loss if first_loss is not None else 0.0),
        "final_loss": float(final_loss if final_loss is not None else 0.0),
        "chance": chance,
        "temporal_reference": spec.temporal_reference,
        "temporal_clean": spec.temporal_clean,
        "val_accuracy": float((val_pred == y_val_np).mean()),
        "test_accuracy": test_accuracy,
        "balanced_accuracy": balanced_accuracy(test_pred, y_test_np, int(data["num_classes"])),
        "r_block": (test_accuracy - chance) / denom,
        "num_classes": int(data["num_classes"]),
        "num_input_features": int(data["num_input_features"]),
        "original_features": int(data["original_features"]),
        "time_steps": int(data["time_steps"]),
        "train_size": int(data["train_size"]),
        "val_size": int(data["val_size"]),
        "test_size": int(data["test_size"]),
        "num_parameters": int(sum(p.numel() for p in model.parameters() if p.requires_grad)),
        "train_seconds": float(time.time() - start_time),
        "status": "DONE",
    }


@torch.no_grad()
def evaluate(model: nn.Module, x: torch.Tensor, y: torch.Tensor, batch_size: int) -> float:
    pred = predict(model, x, batch_size)
    return float((pred == y).float().mean().cpu())


@torch.no_grad()
def predict(model: nn.Module, x: torch.Tensor, batch_size: int) -> torch.Tensor:
    model.eval()
    preds = []
    for start in range(0, x.shape[0], batch_size):
        preds.append(model(x[start : start + batch_size]).argmax(dim=-1))
    return torch.cat(preds, dim=0)


def balanced_accuracy(pred: np.ndarray, y: np.ndarray, num_classes: int) -> float:
    recalls = []
    for cls in range(num_classes):
        mask = y == cls
        if mask.any():
            recalls.append(float((pred[mask] == cls).mean()))
    return float(np.mean(recalls)) if recalls else 0.0


def append_jsonl(path: Path, row: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, sort_keys=True) + "\n")


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fields = sorted({key for row in rows for key in row})
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def mean_ci(values: list[float]) -> tuple[float, float, float]:
    if not values:
        return 0.0, 0.0, 0.0
    mean = float(np.mean(values))
    std = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
    ci = 1.96 * std / math.sqrt(len(values)) if len(values) > 1 else 0.0
    return mean, std, ci


def summarize(rows: list[dict[str, object]], output_root: Path) -> list[dict[str, object]]:
    groups: dict[tuple[str, int], list[dict[str, object]]] = {}
    for row in rows:
        groups.setdefault((str(row["dataset"]), int(row["blocks"])), []).append(row)
    summary = []
    for (dataset, blocks), group in groups.items():
        first = group[0]
        test = [float(row["test_accuracy"]) for row in group]
        val = [float(row["val_accuracy"]) for row in group]
        bal = [float(row["balanced_accuracy"]) for row in group]
        r_block = [float(row["r_block"]) for row in group]
        test_mean, test_std, test_ci = mean_ci(test)
        val_mean, val_std, val_ci = mean_ci(val)
        bal_mean, bal_std, bal_ci = mean_ci(bal)
        r_mean, r_std, r_ci = mean_ci(r_block)
        summary.append(
            {
                "dataset": dataset,
                "dataset_label": first["dataset_label"],
                "blocks": blocks,
                "n": len(group),
                "chance": first["chance"],
                "temporal_reference": first["temporal_reference"],
                "temporal_clean": first["temporal_clean"],
                "val_accuracy_mean": val_mean,
                "val_accuracy_std": val_std,
                "val_accuracy_ci95": val_ci,
                "test_accuracy_mean": test_mean,
                "test_accuracy_std": test_std,
                "test_accuracy_ci95": test_ci,
                "balanced_accuracy_mean": bal_mean,
                "balanced_accuracy_std": bal_std,
                "balanced_accuracy_ci95": bal_ci,
                "r_block_mean": r_mean,
                "r_block_std": r_std,
                "r_block_ci95": r_ci,
                "num_input_features": first["num_input_features"],
                "num_parameters": first["num_parameters"],
                "total_train_seconds": sum(float(row["train_seconds"]) for row in group),
                "interpretation": ladder_action(blocks, r_mean),
            }
        )
    summary.sort(key=lambda row: (str(row["dataset"]), int(row["blocks"])))
    write_csv(output_root / "temporal_resolution_ladder_summary.csv", summary)
    write_markdown(output_root / "temporal_resolution_ladder_summary.md", summary)
    return summary


def fmt(mean: float, ci: float, n: int) -> str:
    if n <= 1:
        return f"{mean:.4f}"
    return f"{mean:.4f} +/- {ci:.4f}"


def ladder_action(blocks: int, r_block: float) -> str:
    if blocks <= 4 and r_block >= 0.75:
        return "coarse envelope may explain most timing utility"
    if blocks >= 8 and r_block < 0.50:
        return "fine temporal arrangement remains important"
    return "intermediate; use cautious timing language"


def write_markdown(path: Path, summary: list[dict[str, object]]) -> None:
    lines = [
        "# NC-E5 Temporal-Resolution Ladder Summary",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        "| Dataset | Blocks | n | Chance | Temporal clean | Test acc | Balanced acc | R_block | Interpretation |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for row in summary:
        n = int(row["n"])
        lines.append(
            "| "
            + " | ".join(
                [
                    str(row["dataset_label"]),
                    str(row["blocks"]),
                    str(n),
                    f"{float(row['chance']):.4f}",
                    f"{float(row['temporal_clean']):.4f}",
                    fmt(float(row["test_accuracy_mean"]), float(row["test_accuracy_ci95"]), n),
                    fmt(float(row["balanced_accuracy_mean"]), float(row["balanced_accuracy_ci95"]), n),
                    fmt(float(row["r_block_mean"]), float(row["r_block_ci95"]), n),
                    str(row["interpretation"]),
                ]
            )
            + " |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_csv_list(raw: str) -> list[str]:
    return [part.strip() for part in raw.split(",") if part.strip()]


def parse_int_list(raw: str) -> list[int]:
    return [int(part.strip()) for part in raw.split(",") if part.strip()]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, default=DEFAULT_RUN_ROOT)
    parser.add_argument("--datasets", default="temporal_shd,ssc")
    parser.add_argument("--blocks", default="2,4,8,16")
    parser.add_argument("--seeds", default="0,1,2")
    parser.add_argument("--epochs", type=int, default=45)
    parser.add_argument("--batch-size", type=int, default=1024)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--weight-decay", type=float, default=1e-4)
    parser.add_argument("--dropout", type=float, default=0.05)
    parser.add_argument("--min-hidden-dim", type=int, default=512)
    parser.add_argument("--max-hidden-dim", type=int, default=1536)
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
        "argv": {k: str(v) if isinstance(v, Path) else v for k, v in vars(args).items()},
        "host": os.uname().nodename,
        "cuda_available": torch.cuda.is_available(),
    }
    (output_root / "run_meta.json").write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    device = torch.device(args.device if torch.cuda.is_available() and args.device.startswith("cuda") else "cpu")
    if device.type == "cuda":
        torch.set_float32_matmul_precision("high")
    datasets = parse_csv_list(args.datasets)
    blocks = parse_int_list(args.blocks)
    seeds = parse_int_list(args.seeds)
    unknown = [key for key in datasets if key not in DATASETS]
    if unknown:
        raise ValueError(f"Unknown datasets: {unknown}")
    print(f"[START] output_root={output_root} device={device} datasets={datasets} blocks={blocks} seeds={seeds}", flush=True)
    if args.dry_run:
        return 0
    records_path = output_root / "records.jsonl"
    if records_path.exists():
        records_path.unlink()
    rows: list[dict[str, object]] = []
    start_all = time.time()
    for dataset in datasets:
        spec = DATASETS[dataset]
        for block in blocks:
            for seed in seeds:
                row = train_one(spec, block, seed, args, device)
                rows.append(row)
                append_jsonl(records_path, row)
                print(
                    f"[DONE] {dataset} B={block} seed={seed} "
                    f"val={row['val_accuracy']:.4f} test={row['test_accuracy']:.4f} R={row['r_block']:.3f}",
                    flush=True,
                )
                summarize(rows, output_root)
    summary = summarize(rows, output_root)
    write_csv(output_root / "records.csv", rows)
    done = {
        "status": "DONE",
        "wall_seconds": int(time.time() - start_all),
        "num_records": len(rows),
        "num_summaries": len(summary),
    }
    (output_root / "done.json").write_text(json.dumps(done, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(done, indent=2, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
