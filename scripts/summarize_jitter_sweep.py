#!/usr/bin/env python
"""Summarize circular jitter sweep JSON outputs."""

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
from pathlib import Path


JITTER_RE = re.compile(r"test_circular_jitter_(\d+)_accuracy")


def load_rows(paths: list[Path]) -> list[dict[str, object]]:
    rows = []
    seen: set[Path] = set()
    for path in paths:
        resolved = path.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        row = json.loads(path.read_text(encoding="utf-8"))
        row["source_file"] = str(path)
        rows.append(row)
    return rows


def jitter_levels(rows: list[dict[str, object]]) -> list[int]:
    levels: set[int] = set()
    for row in rows:
        for key in row:
            match = JITTER_RE.fullmatch(str(key))
            if match:
                levels.add(int(match.group(1)))
    return sorted(levels)


def write_long_csv(rows: list[dict[str, object]], path: Path) -> None:
    levels = jitter_levels(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "dataset_name",
        "model",
        "hidden_dim",
        "epochs",
        "seed",
        "condition",
        "jitter_bins",
        "accuracy",
        "tius",
        "source_file",
    ]
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            base = {
                "dataset_name": row["dataset_name"],
                "model": row["model"],
                "hidden_dim": row["hidden_dim"],
                "epochs": row["epochs"],
                "seed": row["seed"],
                "source_file": row["source_file"],
            }
            writer.writerow({**base, "condition": "clean", "jitter_bins": 0, "accuracy": row["test_accuracy"], "tius": 0.0})
            writer.writerow({**base, "condition": "shuffle", "jitter_bins": "", "accuracy": row["test_shuffle_accuracy"], "tius": row["tius_shuffle"]})
            writer.writerow({**base, "condition": "reverse", "jitter_bins": "", "accuracy": row["test_reverse_accuracy"], "tius": row["tius_reverse"]})
            for level in levels:
                writer.writerow(
                    {
                        **base,
                        "condition": "circular_jitter",
                        "jitter_bins": level,
                        "accuracy": row[f"test_circular_jitter_{level}_accuracy"],
                        "tius": row[f"tius_circular_jitter_{level}"],
                    }
                )


def aggregate(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    levels = jitter_levels(rows)
    output = []
    for level in levels:
        acc_values = [float(row[f"test_circular_jitter_{level}_accuracy"]) for row in rows]
        tius_values = [float(row[f"tius_circular_jitter_{level}"]) for row in rows]
        output.append(
            {
                "condition": "circular_jitter",
                "jitter_bins": level,
                "accuracy_mean": statistics.fmean(acc_values),
                "accuracy_std": statistics.stdev(acc_values) if len(acc_values) > 1 else 0.0,
                "tius_mean": statistics.fmean(tius_values),
                "tius_std": statistics.stdev(tius_values) if len(tius_values) > 1 else 0.0,
                "n": len(acc_values),
            }
        )
    for condition, acc_key, tius_key in [
        ("clean", "test_accuracy", None),
        ("shuffle", "test_shuffle_accuracy", "tius_shuffle"),
        ("reverse", "test_reverse_accuracy", "tius_reverse"),
    ]:
        acc_values = [float(row[acc_key]) for row in rows]
        tius_values = [0.0 for _ in rows] if tius_key is None else [float(row[tius_key]) for row in rows]
        output.append(
            {
                "condition": condition,
                "jitter_bins": "",
                "accuracy_mean": statistics.fmean(acc_values),
                "accuracy_std": statistics.stdev(acc_values) if len(acc_values) > 1 else 0.0,
                "tius_mean": statistics.fmean(tius_values),
                "tius_std": statistics.stdev(tius_values) if len(tius_values) > 1 else 0.0,
                "n": len(acc_values),
            }
        )
    return output


def write_aggregate_csv(rows: list[dict[str, object]], path: Path) -> None:
    agg = aggregate(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["condition", "jitter_bins", "accuracy_mean", "accuracy_std", "tius_mean", "tius_std", "n"]
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in agg:
            writer.writerow(row)


def write_markdown(rows: list[dict[str, object]], path: Path) -> None:
    lines = [
        "# Circular Jitter Sweep",
        "",
        "| Condition | Jitter bins | Accuracy | TIUS | n |",
        "|---|---:|---:|---:|---:|",
    ]
    for row in aggregate(rows):
        jitter = row["jitter_bins"] if row["jitter_bins"] != "" else "-"
        lines.append(
            f"| {row['condition']} | {jitter} | "
            f"{float(row['accuracy_mean']):.4f} +/- {float(row['accuracy_std']):.4f} | "
            f"{float(row['tius_mean']):.4f} +/- {float(row['tius_std']):.4f} | {row['n']} |"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--long-csv", type=Path, required=True)
    parser.add_argument("--aggregate-csv", type=Path, required=True)
    parser.add_argument("--md", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    rows = load_rows(args.inputs)
    rows.sort(key=lambda row: int(row["seed"]))
    write_long_csv(rows, args.long_csv)
    write_aggregate_csv(rows, args.aggregate_csv)
    write_markdown(rows, args.md)
    print(f"rows={len(rows)}")
    print(f"long_csv={args.long_csv}")
    print(f"aggregate_csv={args.aggregate_csv}")
    print(f"md={args.md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
