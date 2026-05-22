#!/usr/bin/env python
"""Run a small classic SHD baseline suite and write one JSON per run."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch

from tempobench.training.shd_classic import SHDClassicRunConfig, run_shd_classic_experiment


MODEL_DEFAULTS = {
    "count_mlp": {"hidden_dim": 512, "batch_size": 128, "select_best_val": False, "jitter_bins": ()},
    "temporal_gru": {"hidden_dim": 256, "batch_size": 64, "select_best_val": True, "jitter_bins": (0, 1, 2, 4, 8, 16, 32)},
    "lif_snn": {"hidden_dim": 512, "batch_size": 64, "select_best_val": True, "jitter_bins": ()},
    "recurrent_lif_snn": {
        "hidden_dim": 256,
        "batch_size": 64,
        "select_best_val": True,
        "jitter_bins": (0, 1, 2, 4, 8, 16, 32),
    },
}


def parse_csv_ints(value: str) -> tuple[int, ...]:
    return tuple(int(part.strip()) for part in value.split(",") if part.strip())


def parse_csv_strs(value: str) -> tuple[str, ...]:
    return tuple(part.strip() for part in value.split(",") if part.strip())


def result_path(output_dir: Path, prefix: str, model: str, seed: int, hidden_dim: int, epochs: int) -> Path:
    short = {"count_mlp": "count", "temporal_gru": "gru", "lif_snn": "lif", "recurrent_lif_snn": "reclif"}.get(model, model)
    return output_dir / f"{prefix}_{short}_seed{seed}_h{hidden_dim}_{epochs}ep.json"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-path", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--prefix", default="shd_classic")
    parser.add_argument("--models", default="count_mlp,recurrent_lif_snn")
    parser.add_argument("--seeds", default="0,1,2")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--val-ratio", type=float, default=0.15)
    parser.add_argument("--num-workers", type=int, default=2)
    parser.add_argument("--skip-existing", action="store_true")
    parser.add_argument("--max-train-batches", type=int, default=None)
    parser.add_argument("--max-eval-batches", type=int, default=None)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    models = parse_csv_strs(args.models)
    seeds = parse_csv_ints(args.seeds)
    written = []
    for model in models:
        if model not in MODEL_DEFAULTS:
            raise ValueError(f"Unsupported model for suite defaults: {model}")
        defaults = MODEL_DEFAULTS[model]
        for seed in seeds:
            config = SHDClassicRunConfig(
                data_path=str(args.data_path),
                model=model,
                hidden_dim=int(defaults["hidden_dim"]),
                epochs=args.epochs,
                batch_size=int(defaults["batch_size"]),
                lr=args.lr,
                seed=seed,
                val_ratio=args.val_ratio,
                num_workers=args.num_workers,
                max_train_batches=args.max_train_batches,
                max_eval_batches=args.max_eval_batches,
                select_best_val=bool(defaults["select_best_val"]),
                jitter_bins=tuple(defaults["jitter_bins"]),
            )
            path = result_path(args.output_dir, args.prefix, model, seed, config.hidden_dim, config.epochs)
            if args.skip_existing and path.exists():
                print(f"[SKIP] {path}")
                written.append(str(path))
                continue
            print(f"[RUN] model={model} seed={seed} hidden={config.hidden_dim} epochs={config.epochs}")
            result = run_shd_classic_experiment(config)
            path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            print(f"[DONE] {path}")
            written.append(str(path))
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
    print(json.dumps({"written": written}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
