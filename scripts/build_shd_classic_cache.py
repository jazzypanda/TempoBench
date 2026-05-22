#!/usr/bin/env python
"""Build a dense NPZ cache for classic SHD through Tonic."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from tempobench.data.shd_classic import SHDDenseSpec, build_shd_dense_cache


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("datasets/raw/shd"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--time-bins", type=int, default=100)
    parser.add_argument("--num-neurons", type=int, default=700)
    parser.add_argument("--manifest", type=Path, default=None)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    summary = build_shd_dense_cache(
        SHDDenseSpec(
            root=args.root,
            output=args.output,
            time_bins=args.time_bins,
            num_neurons=args.num_neurons,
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
