#!/usr/bin/env python
"""Summarize Temporal-SHD/SSC JSON result files."""

from __future__ import annotations

import argparse
import csv
import json
import statistics
from pathlib import Path


FIELDS = [
    "dataset_name",
    "model",
    "seed",
    "epochs",
    "batch_size",
    "hidden_dim",
    "test_accuracy",
    "test_shuffle_accuracy",
    "test_reverse_accuracy",
    "tius_shuffle",
    "tius_reverse",
    "test_ece",
    "test_spike_rate",
    "select_best_val",
    "best_epoch",
    "best_val_accuracy",
    "num_samples",
    "train_size",
    "test_size",
    "source_file",
]


def load_rows(paths: list[Path]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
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


def write_csv(rows: list[dict[str, object]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in FIELDS})


def write_markdown(rows: list[dict[str, object]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Temporal Speech Summary",
        "",
        "## Raw Runs",
        "",
        "| Dataset | Model | Seed | Epochs | Clean | Shuffle | Reverse | TIUS Shuffle | TIUS Reverse | Spike Rate | Interpretation |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for row in rows:
        clean = float(row["test_accuracy"])
        shuffle = float(row["test_shuffle_accuracy"])
        reverse = float(row["test_reverse_accuracy"])
        tius_shuffle = float(row["tius_shuffle"])
        tius_reverse = float(row["tius_reverse"])
        spike_rate = float(row["test_spike_rate"])
        lines.append(
            f"| {row['dataset_name']} | {row['model']} | {row['seed']} | {row['epochs']} | "
            f"{clean:.4f} | {shuffle:.4f} | {reverse:.4f} | {tius_shuffle:.4f} | "
            f"{tius_reverse:.4f} | {spike_rate:.4f} | "
            f"{interpret(str(row['model']), clean, shuffle, reverse, tius_shuffle)} |"
        )
    lines.extend(["", "## Aggregate", ""])
    lines.extend(aggregate_markdown(rows))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def aggregate_markdown(rows: list[dict[str, object]]) -> list[str]:
    groups: dict[tuple[str, str, int, int], list[dict[str, object]]] = {}
    for row in rows:
        key = (
            str(row["dataset_name"]),
            str(row["model"]),
            int(row["hidden_dim"]),
            int(row["epochs"]),
        )
        groups.setdefault(key, []).append(row)

    lines = [
        "| Dataset | Model | Hidden | Epochs | Seeds | Clean | Shuffle | Reverse | TIUS Shuffle | Spike Rate |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for (dataset, model, hidden_dim, epochs), group in sorted(groups.items()):
        seeds = sorted(int(row["seed"]) for row in group)
        clean = mean_std(group, "test_accuracy")
        shuffle = mean_std(group, "test_shuffle_accuracy")
        reverse = mean_std(group, "test_reverse_accuracy")
        tius = mean_std(group, "tius_shuffle")
        spike_rate = mean_std(group, "test_spike_rate")
        lines.append(
            f"| {dataset} | {model} | {hidden_dim} | {epochs} | {seed_range(seeds)} | "
            f"{clean} | {shuffle} | {reverse} | {tius} | {spike_rate} |"
        )
    return lines


def mean_std(rows: list[dict[str, object]], field: str) -> str:
    values = [float(row[field]) for row in rows]
    mean = statistics.fmean(values)
    if len(values) == 1:
        return f"{mean:.4f}"
    std = statistics.stdev(values)
    return f"{mean:.4f} +/- {std:.4f}"


def seed_range(seeds: list[int]) -> str:
    if not seeds:
        return ""
    if len(seeds) == 1:
        return str(seeds[0])
    if seeds == list(range(seeds[0], seeds[-1] + 1)):
        return f"{seeds[0]}-{seeds[-1]}"
    return ",".join(str(seed) for seed in seeds)


def interpret(model: str, clean: float, shuffle: float, reverse: float, tius: float) -> str:
    if model == "count_mlp" and max(abs(clean - shuffle), abs(clean - reverse)) < 0.01:
        return "Timing-invariant count baseline."
    if model == "temporal_gru" and clean > shuffle and tius > 0.5:
        return "Dense temporal baseline confirms learnable timing signal."
    if model in {"lif_snn", "recurrent_lif_snn"} and clean > shuffle and tius > 0.5:
        return "Timing perturbation removes most of the SNN gain."
    return "Exploratory."


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument("--md", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    rows = load_rows(args.inputs)
    rows.sort(key=lambda r: (str(r["dataset_name"]), str(r["model"]), int(r["seed"]), int(r["epochs"])))
    write_csv(rows, args.csv)
    write_markdown(rows, args.md)
    print(f"rows={len(rows)}")
    print(f"csv={args.csv}")
    print(f"md={args.md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
