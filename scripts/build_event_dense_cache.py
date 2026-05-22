#!/usr/bin/env python
"""Build a small dense cache for event-vision smoke experiments."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from tempobench.data.event_vision import EventDenseSpec, build_event_dense_cache


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default="nmnist", choices=["nmnist", "dvsgesture"])
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--time-bins", type=int, default=20)
    parser.add_argument("--spatial-downsample", type=int, default=2)
    parser.add_argument("--max-train-samples", type=int, default=2000)
    parser.add_argument("--max-test-samples", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--manifest", type=Path, default=None)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    summary = build_event_dense_cache(
        EventDenseSpec(
            root=args.root,
            output=args.output,
            dataset=args.dataset,
            time_bins=args.time_bins,
            spatial_downsample=args.spatial_downsample,
            max_train_samples=args.max_train_samples,
            max_test_samples=args.max_test_samples,
            seed=args.seed,
        )
    )
    text = json.dumps(summary, indent=2, sort_keys=True)
    print(text)
    if args.manifest:
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        args.manifest.write_text(text + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
