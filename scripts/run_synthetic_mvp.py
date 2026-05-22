#!/usr/bin/env python
"""Run a synthetic TempoBench MVP experiment."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch

from tempobench.training.synthetic import SyntheticRunConfig, run_synthetic_experiment


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", default="interval_code", choices=["rate_only", "interval_code", "coincidence_code", "polychrony_code", "mixed_code"])
    parser.add_argument("--model", default="lif_snn", choices=["count_mlp", "lif_snn"])
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--num-samples", type=int, default=2048)
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--time-steps", type=int, default=16)
    parser.add_argument("--input-dim", type=int, default=32)
    parser.add_argument("--hidden-dim", type=int, default=64)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output", type=Path, default=None)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config = SyntheticRunConfig(
        task=args.task,
        model=args.model,
        epochs=args.epochs,
        num_samples=args.num_samples,
        batch_size=args.batch_size,
        time_steps=args.time_steps,
        input_dim=args.input_dim,
        hidden_dim=args.hidden_dim,
        seed=args.seed,
    )
    result = run_synthetic_experiment(config)
    print(json.dumps(result, indent=2, sort_keys=True))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
