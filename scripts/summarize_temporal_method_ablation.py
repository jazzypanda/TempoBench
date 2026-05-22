#!/usr/bin/env python
"""Summarize one-seed or multi-seed Temporal-SHD method ablations."""

from __future__ import annotations

import argparse
import csv
import json
import statistics
from pathlib import Path


METRICS = [
    "clean_acc",
    "jitter2_acc",
    "shuffle_acc",
    "reverse_acc",
    "tius_jitter2",
    "tius_shuffle",
    "ece",
    "spike_rate",
]


def metric_value(row: dict[str, object], metric: str) -> float:
    if metric == "clean_acc":
        return float(row["test_accuracy"])
    if metric == "jitter2_acc":
        if "test_jitter_accuracy" in row:
            return float(row["test_jitter_accuracy"])
        return float(row["test_circular_jitter_2_accuracy"])
    if metric == "shuffle_acc":
        return float(row["test_shuffle_accuracy"])
    if metric == "reverse_acc":
        return float(row["test_reverse_accuracy"])
    if metric == "tius_jitter2":
        if "tius_jitter" in row:
            return float(row["tius_jitter"])
        return float(row["tius_circular_jitter_2"])
    if metric == "tius_shuffle":
        return float(row["tius_shuffle"])
    if metric == "ece":
        return float(row["test_ece"])
    if metric == "spike_rate":
        return float(row["test_spike_rate"])
    raise KeyError(metric)


def label_from_path(path: Path) -> str:
    stem = path.stem
    for token in ["temporal_shd_", "_reclif_h256_20ep", "_h256_20ep"]:
        stem = stem.replace(token, "")
    stem = stem.replace("_seed0", "").replace("_seed1", "").replace("_seed2", "")
    return stem


def parse_input(spec: str) -> tuple[str, Path]:
    if "=" in spec:
        label, path = spec.split("=", maxsplit=1)
        return label, Path(path)
    path = Path(spec)
    return label_from_path(path), path


def load_rows(specs: list[str]) -> list[dict[str, object]]:
    rows = []
    for spec in specs:
        label, path = parse_input(spec)
        row = json.loads(path.read_text(encoding="utf-8"))
        row["method_label"] = label
        row["source_file"] = str(path)
        rows.append(row)
    return rows


def write_long_csv(rows: list[dict[str, object]], path: Path) -> None:
    fields = [
        "method",
        "seed",
        "method_field",
        "consistency_weight",
        "counter_entropy_weight",
        "spike_weight",
        "clean_acc",
        "jitter2_acc",
        "shuffle_acc",
        "reverse_acc",
        "tius_jitter2",
        "tius_shuffle",
        "ece",
        "spike_rate",
        "source_file",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in sorted(rows, key=lambda item: (str(item["method_label"]), int(item["seed"]))):
            writer.writerow(
                {
                    "method": row["method_label"],
                    "seed": row["seed"],
                    "method_field": row.get("method", "ce_baseline"),
                    "consistency_weight": row.get("consistency_weight", ""),
                    "counter_entropy_weight": row.get("counter_entropy_weight", ""),
                    "spike_weight": row.get("spike_weight", ""),
                    "source_file": row["source_file"],
                    **{metric: metric_value(row, metric) for metric in METRICS},
                }
            )


def aggregate(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    groups: dict[str, list[dict[str, object]]] = {}
    for row in rows:
        groups.setdefault(str(row["method_label"]), []).append(row)
    output = []
    for method, group in sorted(groups.items()):
        summary: dict[str, object] = {
            "method": method,
            "n": len(group),
            "seeds": " ".join(str(row["seed"]) for row in sorted(group, key=lambda item: int(item["seed"]))),
        }
        for metric in METRICS:
            values = [metric_value(row, metric) for row in group]
            summary[f"{metric}_mean"] = statistics.fmean(values)
            summary[f"{metric}_std"] = statistics.stdev(values) if len(values) > 1 else 0.0
        output.append(summary)
    return output


def write_aggregate_csv(rows: list[dict[str, object]], path: Path) -> None:
    fields = ["method", "n", "seeds"]
    for metric in METRICS:
        fields.extend([f"{metric}_mean", f"{metric}_std"])
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(aggregate(rows))


def write_markdown(rows: list[dict[str, object]], path: Path) -> None:
    lines = [
        "# Temporal-SHD Method Ablation",
        "",
        "| Method | n | Clean | Jitter2 | Shuffle | Reverse | TIUS jitter2 | TIUS shuffle | ECE | Spike rate |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in aggregate(rows):
        def fmt(metric: str) -> str:
            return f"{float(row[f'{metric}_mean']):.4f} +/- {float(row[f'{metric}_std']):.4f}"

        lines.append(
            f"| {row['method']} | {row['n']} | {fmt('clean_acc')} | {fmt('jitter2_acc')} | "
            f"{fmt('shuffle_acc')} | {fmt('reverse_acc')} | {fmt('tius_jitter2')} | "
            f"{fmt('tius_shuffle')} | {fmt('ece')} | {fmt('spike_rate')} |"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("inputs", nargs="+", help="Either path or label=path.")
    parser.add_argument("--long-csv", type=Path, required=True)
    parser.add_argument("--aggregate-csv", type=Path, required=True)
    parser.add_argument("--md", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    rows = load_rows(args.inputs)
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
