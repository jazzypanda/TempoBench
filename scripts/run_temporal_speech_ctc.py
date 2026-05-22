#!/usr/bin/env python
"""Run CE/jitter/CTC training smoke experiments on dense Temporal-SHD."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader

from tempobench.data.temporal_speech import DenseSpikeDataset, load_temporal_speech_arrays, split_indices
from tempobench.data.transforms import rate_preserving_circular_time_jitter, rate_preserving_time_shuffle, time_reverse
from tempobench.metrics.classification import accuracy, expected_calibration_error
from tempobench.metrics.timing import temporal_information_utility_score
from tempobench.training.temporal_speech import build_model


@dataclass(frozen=True)
class CTCRunConfig:
    dataset_name: str = "shd_norm"
    data_path: str = "datasets/raw/temporal-shd/shd_norm.mat"
    method: str = "ctc"
    model: str = "recurrent_lif_snn"
    hidden_dim: int = 256
    epochs: int = 5
    batch_size: int = 64
    lr: float = 1e-3
    seed: int = 0
    train_ratio: float = 0.60
    val_ratio: float = 0.15
    test_ratio: float = 0.15
    num_workers: int = 0
    max_train_batches: int | None = None
    max_eval_batches: int | None = None
    select_best_val: bool = True
    jitter_bins: int = 2
    eval_jitter_bins: str = "2"
    consistency_weight: float = 0.5
    counter_entropy_weight: float = 0.05
    spike_weight: float = 0.001
    temperature: float = 2.0


def run_ctc_experiment(config: CTCRunConfig, device: torch.device | None = None) -> dict[str, float | int | str]:
    torch.manual_seed(config.seed)
    device = device or torch.device("cuda" if torch.cuda.is_available() else "cpu")
    x, y = load_temporal_speech_arrays(config.data_path)
    n, num_neurons, time_steps = x.shape
    num_classes = int(y.max()) + 1
    splits = split_indices(n, config.train_ratio, config.val_ratio, config.test_ratio)

    train_set = DenseSpikeDataset(x[splits["train"]], y[splits["train"]], time_first=True)
    val_set = DenseSpikeDataset(x[splits["val"]], y[splits["val"]], time_first=True)
    test_set = DenseSpikeDataset(x[splits["test"]], y[splits["test"]], time_first=True)
    train_loader = DataLoader(
        train_set,
        batch_size=config.batch_size,
        shuffle=True,
        num_workers=config.num_workers,
        pin_memory=torch.cuda.is_available(),
        drop_last=True,
    )
    val_loader = DataLoader(val_set, batch_size=config.batch_size, shuffle=False, num_workers=config.num_workers)
    test_loader = DataLoader(test_set, batch_size=config.batch_size, shuffle=False, num_workers=config.num_workers)

    model = build_model(config.model, num_neurons, config.hidden_dim, num_classes).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=config.lr)
    criterion = nn.CrossEntropyLoss()
    generator = torch.Generator(device=device).manual_seed(1234 + config.seed)
    first_loss = None
    final_loss = None
    best_epoch = -1
    best_val_accuracy = -1.0
    best_state: dict[str, torch.Tensor] | None = None
    val_history: list[dict[str, float | int]] = []

    for epoch in range(config.epochs):
        model.train()
        for batch_idx, (spikes, labels) in enumerate(train_loader):
            if config.max_train_batches is not None and batch_idx >= config.max_train_batches:
                break
            spikes = spikes.to(device, non_blocking=True)
            labels = labels.to(device, non_blocking=True)
            logits_clean, rate_clean = model(spikes)
            loss = criterion(logits_clean, labels)

            if config.method in {"jitter_aug", "ctc"}:
                jittered = rate_preserving_circular_time_jitter(
                    spikes,
                    max_shift=config.jitter_bins,
                    generator=generator,
                )
                logits_jitter, rate_jitter = model(jittered)
                loss = loss + criterion(logits_jitter, labels)
                if config.method == "ctc":
                    loss = loss + config.consistency_weight * kl_consistency(
                        logits_clean,
                        logits_jitter,
                        temperature=config.temperature,
                    )
                    shuffled = rate_preserving_time_shuffle(spikes, generator=generator)
                    logits_shuffle, _rate_shuffle = model(shuffled)
                    loss = loss - config.counter_entropy_weight * entropy(logits_shuffle)
                rate_for_penalty = 0.5 * (rate_clean + rate_jitter)
            else:
                rate_for_penalty = rate_clean

            loss = loss + config.spike_weight * rate_for_penalty
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
            if first_loss is None:
                first_loss = float(loss.detach().cpu())
            final_loss = float(loss.detach().cpu())

        if config.select_best_val:
            epoch_val = evaluate(model, val_loader, device, max_batches=config.max_eval_batches)
            val_history.append(
                {
                    "epoch": int(epoch),
                    "accuracy": float(epoch_val["accuracy"]),
                    "ece": float(epoch_val["ece"]),
                    "spike_rate": float(epoch_val["spike_rate"]),
                }
            )
            if epoch_val["accuracy"] > best_val_accuracy:
                best_val_accuracy = epoch_val["accuracy"]
                best_epoch = epoch
                best_state = {key: value.detach().cpu().clone() for key, value in model.state_dict().items()}

    if best_state is not None:
        model.load_state_dict(best_state)
        model.to(device)

    val_clean = evaluate(model, val_loader, device, max_batches=config.max_eval_batches)
    test_clean = evaluate(model, test_loader, device, max_batches=config.max_eval_batches)
    test_shuffle = evaluate(model, test_loader, device, transform="shuffle", max_batches=config.max_eval_batches)
    test_reverse = evaluate(model, test_loader, device, transform="reverse", max_batches=config.max_eval_batches)
    chance = 1.0 / num_classes
    eval_jitter_bins = parse_jitter_bins(config.eval_jitter_bins)
    jitter_results: dict[str, float] = {}
    selected_jitter_accuracy = 0.0
    selected_jitter_tius = 0.0
    for level in eval_jitter_bins:
        test_jitter = evaluate(model, test_loader, device, transform=f"jitter:{level}", max_batches=config.max_eval_batches)
        jitter_results[f"test_circular_jitter_{level}_accuracy"] = test_jitter["accuracy"]
        jitter_results[f"tius_circular_jitter_{level}"] = temporal_information_utility_score(
            test_clean["accuracy"],
            test_jitter["accuracy"],
            chance,
        )
        if level == config.jitter_bins:
            selected_jitter_accuracy = test_jitter["accuracy"]
            selected_jitter_tius = jitter_results[f"tius_circular_jitter_{level}"]
    if config.jitter_bins not in eval_jitter_bins:
        test_jitter = evaluate(model, test_loader, device, transform=f"jitter:{config.jitter_bins}", max_batches=config.max_eval_batches)
        selected_jitter_accuracy = test_jitter["accuracy"]
        selected_jitter_tius = temporal_information_utility_score(test_clean["accuracy"], test_jitter["accuracy"], chance)
        jitter_results[f"test_circular_jitter_{config.jitter_bins}_accuracy"] = selected_jitter_accuracy
        jitter_results[f"tius_circular_jitter_{config.jitter_bins}"] = selected_jitter_tius

    return {
        **asdict(config),
        **jitter_results,
        "device": str(device),
        "num_samples": int(n),
        "num_neurons": int(num_neurons),
        "time_steps": int(time_steps),
        "num_classes": int(num_classes),
        "train_size": int(len(train_set)),
        "val_size": int(len(val_set)),
        "test_size": int(len(test_set)),
        "first_loss": float(first_loss if first_loss is not None else 0.0),
        "final_loss": float(final_loss if final_loss is not None else 0.0),
        "best_epoch": int(best_epoch),
        "best_val_accuracy": float(best_val_accuracy),
        "val_history": val_history,
        "val_accuracy": val_clean["accuracy"],
        "val_ece": val_clean["ece"],
        "test_accuracy": test_clean["accuracy"],
        "test_ece": test_clean["ece"],
        "test_spike_rate": test_clean["spike_rate"],
        "test_shuffle_accuracy": test_shuffle["accuracy"],
        "test_reverse_accuracy": test_reverse["accuracy"],
        "test_jitter_accuracy": selected_jitter_accuracy,
        "tius_shuffle": temporal_information_utility_score(test_clean["accuracy"], test_shuffle["accuracy"], chance),
        "tius_reverse": temporal_information_utility_score(test_clean["accuracy"], test_reverse["accuracy"], chance),
        "tius_jitter": selected_jitter_tius,
    }


def parse_jitter_bins(raw: str) -> list[int]:
    levels = sorted({int(item.strip()) for item in raw.split(",") if item.strip()})
    if not levels:
        raise ValueError("eval_jitter_bins must contain at least one integer")
    return levels


def kl_consistency(logits_clean: torch.Tensor, logits_aug: torch.Tensor, temperature: float) -> torch.Tensor:
    with torch.no_grad():
        target = F.softmax(logits_clean / temperature, dim=-1)
    log_prob = F.log_softmax(logits_aug / temperature, dim=-1)
    return F.kl_div(log_prob, target, reduction="batchmean") * (temperature**2)


def entropy(logits: torch.Tensor) -> torch.Tensor:
    probs = F.softmax(logits, dim=-1)
    log_probs = F.log_softmax(logits, dim=-1)
    return -(probs * log_probs).sum(dim=-1).mean()


@torch.no_grad()
def evaluate(
    model: nn.Module,
    loader: DataLoader,
    device: torch.device,
    transform: str | None = None,
    max_batches: int | None = None,
) -> dict[str, float]:
    model.eval()
    logits_all = []
    labels_all = []
    spike_rates = []
    generator = torch.Generator(device=device).manual_seed(12345)
    for batch_idx, (spikes, labels) in enumerate(loader):
        if max_batches is not None and batch_idx >= max_batches:
            break
        spikes = spikes.to(device, non_blocking=True)
        labels = labels.to(device, non_blocking=True)
        if transform == "shuffle":
            spikes = rate_preserving_time_shuffle(spikes, generator=generator)
        elif transform == "reverse":
            spikes = time_reverse(spikes)
        elif transform and transform.startswith("jitter:"):
            spikes = rate_preserving_circular_time_jitter(
                spikes,
                max_shift=int(transform.split(":", maxsplit=1)[1]),
                generator=generator,
            )
        logits, rate = model(spikes)
        logits_all.append(logits)
        labels_all.append(labels)
        spike_rates.append(rate.detach())
    logits_cat = torch.cat(logits_all)
    labels_cat = torch.cat(labels_all)
    return {
        "accuracy": float(accuracy(logits_cat, labels_cat).cpu()),
        "ece": float(expected_calibration_error(logits_cat, labels_cat).cpu()),
        "spike_rate": float(torch.stack(spike_rates).mean().cpu()),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset-name", default="shd_norm")
    parser.add_argument("--data-path", type=Path, required=True)
    parser.add_argument("--method", default="ctc", choices=["ce", "jitter_aug", "ctc"])
    parser.add_argument("--model", default="recurrent_lif_snn", choices=["temporal_gru", "lif_snn", "recurrent_lif_snn"])
    parser.add_argument("--hidden-dim", type=int, default=256)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--num-workers", type=int, default=0)
    parser.add_argument("--max-train-batches", type=int, default=None)
    parser.add_argument("--max-eval-batches", type=int, default=None)
    parser.add_argument("--no-select-best-val", action="store_true")
    parser.add_argument("--jitter-bins", type=int, default=2)
    parser.add_argument(
        "--eval-jitter-bins",
        default="2",
        help="Comma-separated circular jitter levels to evaluate without retraining, e.g. '0,1,2,4,8,16,32'.",
    )
    parser.add_argument("--consistency-weight", type=float, default=0.5)
    parser.add_argument("--counter-entropy-weight", type=float, default=0.05)
    parser.add_argument("--spike-weight", type=float, default=0.001)
    parser.add_argument("--temperature", type=float, default=2.0)
    parser.add_argument("--output", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config = CTCRunConfig(
        dataset_name=args.dataset_name,
        data_path=str(args.data_path),
        method=args.method,
        model=args.model,
        hidden_dim=args.hidden_dim,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        seed=args.seed,
        num_workers=args.num_workers,
        max_train_batches=args.max_train_batches,
        max_eval_batches=args.max_eval_batches,
        select_best_val=not args.no_select_best_val,
        jitter_bins=args.jitter_bins,
        eval_jitter_bins=args.eval_jitter_bins,
        consistency_weight=args.consistency_weight,
        counter_entropy_weight=args.counter_entropy_weight,
        spike_weight=args.spike_weight,
        temperature=args.temperature,
    )
    result = run_ctc_experiment(config)
    print(json.dumps(result, indent=2, sort_keys=True))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
