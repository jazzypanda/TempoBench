#!/usr/bin/env python
"""Run a small synthetic task/model matrix and write JSONL results."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from tempobench.training.synthetic import SyntheticRunConfig, run_synthetic_experiment


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks", nargs="+", default=["rate_only", "interval_code", "coincidence_code", "polychrony_code"])
    parser.add_argument("--models", nargs="+", default=["count_mlp", "lif_snn"])
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--num-samples", type=int, default=2048)
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--output", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as f:
        for task in args.tasks:
            for model in args.models:
                config = SyntheticRunConfig(
                    task=task,
                    model=model,
                    epochs=args.epochs,
                    num_samples=args.num_samples,
                    batch_size=args.batch_size,
                )
                result = run_synthetic_experiment(config)
                line = json.dumps(result, sort_keys=True)
                print(line, flush=True)
                f.write(line + "\n")
    print(f"SYNTHETIC_MATRIX_OK output={args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
