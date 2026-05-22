#!/usr/bin/env python
"""Run a Temporal-SHD/SSC MVP baseline experiment."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch

from tempobench.training.temporal_speech import TemporalSpeechRunConfig, run_temporal_speech_experiment


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset-name", default="shd_norm")
    parser.add_argument("--data-path", type=Path, required=True)
    parser.add_argument("--model", default="count_mlp", choices=["count_mlp", "temporal_gru", "lif_snn", "recurrent_lif_snn"])
    parser.add_argument("--hidden-dim", type=int, default=128)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--num-workers", type=int, default=2)
    parser.add_argument("--max-train-batches", type=int, default=None)
    parser.add_argument("--max-eval-batches", type=int, default=None)
    parser.add_argument("--select-best-val", action="store_true")
    parser.add_argument("--jitter-bins", default="")
    parser.add_argument("--output", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config = TemporalSpeechRunConfig(
        dataset_name=args.dataset_name,
        data_path=str(args.data_path),
        model=args.model,
        hidden_dim=args.hidden_dim,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        seed=args.seed,
        num_workers=args.num_workers,
        max_train_batches=args.max_train_batches,
        max_eval_batches=args.max_eval_batches,
        select_best_val=args.select_best_val,
        jitter_bins=parse_int_list(args.jitter_bins),
    )
    result = run_temporal_speech_experiment(config)
    print(json.dumps(result, indent=2, sort_keys=True))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    return 0


def parse_int_list(value: str) -> tuple[int, ...]:
    if not value.strip():
        return ()
    return tuple(int(part) for part in value.split(",") if part.strip())


if __name__ == "__main__":
    raise SystemExit(main())
