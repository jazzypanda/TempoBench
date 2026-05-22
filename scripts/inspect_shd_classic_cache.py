#!/usr/bin/env python
"""Inspect a classic SHD dense NPZ cache."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-path", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=None)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    data = np.load(args.data_path)
    x_train = data["x_train"]
    y_train = data["y_train"]
    x_test = data["x_test"]
    y_test = data["y_test"]
    num_classes = int(max(y_train.max(), y_test.max())) + 1
    summary = {
        "path": str(args.data_path),
        "x_train_shape": list(x_train.shape),
        "x_test_shape": list(x_test.shape),
        "y_train_shape": list(y_train.shape),
        "y_test_shape": list(y_test.shape),
        "num_classes": num_classes,
        "train_class_counts": np.bincount(y_train, minlength=num_classes).astype(int).tolist(),
        "test_class_counts": np.bincount(y_test, minlength=num_classes).astype(int).tolist(),
        "train_spike_rate": float(x_train.mean()),
        "test_spike_rate": float(x_test.mean()),
        "train_nonzero_fraction": float((x_train > 0).mean()),
        "test_nonzero_fraction": float((x_test > 0).mean()),
    }
    text = json.dumps(summary, indent=2, sort_keys=True)
    print(text)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
