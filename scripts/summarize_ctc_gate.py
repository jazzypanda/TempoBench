#!/usr/bin/env python
"""Summarize the Temporal-SHD CE vs CTC-light gate experiment."""

from __future__ import annotations

import argparse
import csv
import json
import statistics
from pathlib import Path


METRICS = [
    ("clean_acc", "Accuracy on clean Temporal-SHD", "higher"),
    ("jitter2_acc", "Accuracy under rate-preserving circular jitter +/-2 bins", "higher"),
    ("shuffle_acc", "Accuracy after rate-preserving temporal shuffle", "lower"),
    ("reverse_acc", "Accuracy after time reversal", "lower"),
    ("tius_jitter2", "Temporal instability under jitter2", "lower"),
    ("tius_shuffle", "Temporal instability under shuffle", "higher"),
    ("ece", "Expected calibration error", "lower"),
    ("spike_rate", "Mean spike rate", "lower"),
]


def load_rows(paths: list[Path], method: str) -> list[dict[str, object]]:
    rows = []
    seen: set[Path] = set()
    for path in paths:
        resolved = path.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        row = json.loads(path.read_text(encoding="utf-8"))
        row["method_label"] = method
        row["source_file"] = str(path)
        rows.append(row)
    return rows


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


def write_long_csv(rows: list[dict[str, object]], path: Path) -> None:
    fields = [
        "method",
        "seed",
        "dataset_name",
        "model",
        "hidden_dim",
        "epochs",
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
                    "dataset_name": row["dataset_name"],
                    "model": row["model"],
                    "hidden_dim": row["hidden_dim"],
                    "epochs": row["epochs"],
                    "source_file": row["source_file"],
                    **{metric: metric_value(row, metric) for metric, _desc, _direction in METRICS},
                }
            )


def aggregate(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    groups: dict[str, list[dict[str, object]]] = {}
    for row in rows:
        groups.setdefault(str(row["method_label"]), []).append(row)

    output = []
    for method, group in sorted(groups.items()):
        for metric, desc, direction in METRICS:
            values = [metric_value(row, metric) for row in group]
            output.append(
                {
                    "method": method,
                    "metric": metric,
                    "description": desc,
                    "direction": direction,
                    "mean": statistics.fmean(values),
                    "std": statistics.stdev(values) if len(values) > 1 else 0.0,
                    "n": len(values),
                }
            )
    return output


def write_aggregate_csv(rows: list[dict[str, object]], path: Path) -> None:
    fields = ["method", "metric", "description", "direction", "mean", "std", "n"]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(aggregate(rows))


def aggregate_lookup(rows: list[dict[str, object]]) -> dict[tuple[str, str], dict[str, object]]:
    return {(str(row["method"]), str(row["metric"])): row for row in aggregate(rows)}


def write_markdown(rows: list[dict[str, object]], path: Path, baseline: str, candidate: str) -> None:
    agg = aggregate_lookup(rows)
    lines = [
        "# Temporal-SHD CE vs CTC-light Gate",
        "",
        "| Metric | Direction | CE | CTC-light | Delta CTC-CE | n |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for metric, _desc, direction in METRICS:
        ce = agg[(baseline, metric)]
        ctc = agg[(candidate, metric)]
        delta = float(ctc["mean"]) - float(ce["mean"])
        lines.append(
            f"| {metric} | {direction} | "
            f"{float(ce['mean']):.4f} +/- {float(ce['std']):.4f} | "
            f"{float(ctc['mean']):.4f} +/- {float(ctc['std']):.4f} | "
            f"{delta:+.4f} | {ctc['n']} |"
        )

    ce_clean = float(agg[(baseline, "clean_acc")]["mean"])
    ctc_clean = float(agg[(candidate, "clean_acc")]["mean"])
    ctc_spike_delta = float(agg[(candidate, "spike_rate")]["mean"]) - float(agg[(baseline, "spike_rate")]["mean"])
    ctc_ece_delta = float(agg[(candidate, "ece")]["mean"]) - float(agg[(baseline, "ece")]["mean"])
    clean_drop = ce_clean - ctc_clean
    lines.extend(
        [
            "",
            "## Gate Readout",
            "",
            f"- Clean accuracy drop: {clean_drop:.4f}.",
            f"- Spike-rate delta: {ctc_spike_delta:+.4f}.",
            f"- ECE delta: {ctc_ece_delta:+.4f}.",
            "- A useful method track should keep clean accuracy within roughly 0.02-0.03 absolute while improving at least one reliability or efficiency metric.",
        ]
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ce", nargs="+", type=Path, required=True)
    parser.add_argument("--ctc", nargs="+", type=Path, required=True)
    parser.add_argument("--long-csv", type=Path, required=True)
    parser.add_argument("--aggregate-csv", type=Path, required=True)
    parser.add_argument("--md", type=Path, required=True)
    parser.add_argument("--ce-label", default="CE")
    parser.add_argument("--ctc-label", default="CTC-light")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    rows = load_rows(args.ce, args.ce_label) + load_rows(args.ctc, args.ctc_label)
    write_long_csv(rows, args.long_csv)
    write_aggregate_csv(rows, args.aggregate_csv)
    write_markdown(rows, args.md, args.ce_label, args.ctc_label)
    print(f"rows={len(rows)}")
    print(f"long_csv={args.long_csv}")
    print(f"aggregate_csv={args.aggregate_csv}")
    print(f"md={args.md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
