#!/usr/bin/env python
"""Inspect Temporal-SHD/SSC dense files and splits."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from tempobench.data.temporal_speech import TemporalSpeechSpec, load_temporal_speech_arrays, split_indices, temporal_speech_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("datasets/raw/temporal-shd"))
    parser.add_argument("--name", default="shd_norm", choices=["shd_norm", "ssc_norm"])
    parser.add_argument("--output", type=Path, default=None)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    spec = TemporalSpeechSpec(name=args.name, root=args.root)
    path = temporal_speech_path(spec.root, spec.name)
    x, y = load_temporal_speech_arrays(path)
    splits = split_indices(len(y), spec.train_ratio, spec.val_ratio, spec.test_ratio)
    info = {
        "name": args.name,
        "path": str(path),
        "x_shape_neuron_time": list(x.shape),
        "y_shape": list(y.shape),
        "num_classes": int(np.unique(y).size),
        "class_counts": np.bincount(y).astype(int).tolist(),
        "spike_rate": float(x.mean()),
        "split_sizes": {key: int(len(value)) for key, value in splits.items()},
    }
    text = json.dumps(info, indent=2, sort_keys=True)
    print(text)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
