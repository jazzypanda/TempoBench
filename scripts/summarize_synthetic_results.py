#!/usr/bin/env python
"""Summarize and plot synthetic TempoBench JSONL outputs."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

def load_rows(paths: list[Path]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for path in paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                row = json.loads(line)
                row["source_file"] = str(path)
                rows.append(row)
    return rows


def write_csv(rows: list[dict[str, object]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "task",
        "model",
        "clean_accuracy",
        "shuffle_accuracy",
        "reverse_accuracy",
        "tius_shuffle",
        "tius_reverse",
        "clean_ece",
        "clean_spike_rate",
        "epochs",
        "num_samples",
        "seed",
        "source_file",
    ]
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in fields})


def write_markdown(rows: list[dict[str, object]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Synthetic MVP Summary",
        "",
        "| Task | Model | Clean | Shuffle | Reverse | TIUS Shuffle | Spike Rate | Interpretation |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for row in rows:
        clean = float(row["clean_accuracy"])
        shuffle = float(row["shuffle_accuracy"])
        reverse = float(row["reverse_accuracy"])
        tius = float(row["tius_shuffle"])
        spike_rate = float(row["clean_spike_rate"])
        interpretation = interpret(str(row["task"]), str(row["model"]), clean, shuffle, tius)
        lines.append(
            f"| {row['task']} | {row['model']} | {clean:.3f} | {shuffle:.3f} | "
            f"{reverse:.3f} | {tius:.3f} | {spike_rate:.3f} | {interpretation} |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def interpret(task: str, model: str, clean: float, shuffle: float, tius: float) -> str:
    if task == "rate_only" and abs(clean - shuffle) < 0.02:
        return "Timing not required."
    if model == "count_mlp" and clean < 0.35:
        return "Count baseline near chance."
    if model == "lif_snn" and tius > 0.5:
        return "Timing destruction collapses performance."
    return "Exploratory."


def plot(rows: list[dict[str, object]], path: Path) -> None:
    import matplotlib.pyplot as plt

    path.parent.mkdir(parents=True, exist_ok=True)
    labels = [f"{row['task']}\n{row['model']}" for row in rows]
    clean = [float(row["clean_accuracy"]) for row in rows]
    shuffle = [float(row["shuffle_accuracy"]) for row in rows]
    reverse = [float(row["reverse_accuracy"]) for row in rows]
    x = range(len(rows))
    width = 0.26

    fig, ax = plt.subplots(figsize=(max(8, len(rows) * 1.1), 4.8))
    ax.bar([i - width for i in x], clean, width=width, label="clean", color="#2f6f9f")
    ax.bar(list(x), shuffle, width=width, label="time shuffle", color="#d9903d")
    ax.bar([i + width for i in x], reverse, width=width, label="time reverse", color="#8a5fbf")
    ax.axhline(0.25, color="#444444", linestyle="--", linewidth=1, label="chance")
    ax.set_ylabel("Accuracy")
    ax.set_ylim(0, 1.05)
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, rotation=35, ha="right")
    ax.set_title("Synthetic rate-vs-timing controls")
    ax.legend(frameon=False, ncols=4, loc="upper center", bbox_to_anchor=(0.5, 1.13))
    ax.grid(axis="y", alpha=0.2)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument("--md", type=Path, required=True)
    parser.add_argument("--fig", type=Path, default=None)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    rows = load_rows(args.inputs)
    rows.sort(key=lambda r: (str(r["task"]), str(r["model"])))
    write_csv(rows, args.csv)
    write_markdown(rows, args.md)
    if args.fig:
        plot(rows, args.fig)
    print(f"rows={len(rows)}")
    print(f"csv={args.csv}")
    print(f"md={args.md}")
    if args.fig:
        print(f"fig={args.fig}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
