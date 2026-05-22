#!/usr/bin/env python
"""Run classic SHD dense-cache MVP baselines."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch

from tempobench.training.shd_classic import SHDClassicRunConfig, run_shd_classic_experiment


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset-name", default="shd_classic")
    parser.add_argument("--data-path", type=Path, required=True)
    parser.add_argument("--model", default="count_mlp", choices=["count_mlp", "temporal_gru", "lif_snn", "recurrent_lif_snn"])
    parser.add_argument("--hidden-dim", type=int, default=256)
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--val-ratio", type=float, default=0.15)
    parser.add_argument("--num-workers", type=int, default=2)
    parser.add_argument("--max-train-batches", type=int, default=None)
    parser.add_argument("--max-eval-batches", type=int, default=None)
    parser.add_argument("--select-best-val", action="store_true")
    parser.add_argument(
        "--jitter-bins",
        default="",
        help="Comma-separated circular jitter levels to evaluate, e.g. '0,1,2,4,8,16,32'.",
    )
    parser.add_argument("--output", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config = SHDClassicRunConfig(
        dataset_name=args.dataset_name,
        data_path=str(args.data_path),
        model=args.model,
        hidden_dim=args.hidden_dim,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        seed=args.seed,
        val_ratio=args.val_ratio,
        num_workers=args.num_workers,
        max_train_batches=args.max_train_batches,
        max_eval_batches=args.max_eval_batches,
        select_best_val=args.select_best_val,
        jitter_bins=parse_jitter_bins(args.jitter_bins),
    )
    result = run_shd_classic_experiment(config)
    print(json.dumps(result, indent=2, sort_keys=True))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    return 0


def parse_jitter_bins(value: str) -> tuple[int, ...]:
    if not value.strip():
        return ()
    levels = tuple(int(part.strip()) for part in value.split(",") if part.strip())
    if any(level < 0 for level in levels):
        raise ValueError("--jitter-bins must be non-negative")
    return levels


if __name__ == "__main__":
    raise SystemExit(main())
