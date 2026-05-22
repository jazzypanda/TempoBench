#!/usr/bin/env python
"""Summarize and plot circular-jitter sweeps across methods."""

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
from pathlib import Path


JITTER_RE = re.compile(r"test_circular_jitter_(\d+)_accuracy")
COLORS = ["#2f6f9f", "#c7522a", "#6f7f4f", "#7a4f9a", "#8f6f2a", "#2f7d63"]


def parse_input(spec: str) -> tuple[str, Path]:
    if "=" not in spec:
        raise ValueError(f"Input must be label=path, got: {spec}")
    label, path = spec.split("=", maxsplit=1)
    return label, Path(path)


def load_rows(specs: list[str]) -> list[dict[str, object]]:
    rows = []
    for spec in specs:
        label, path = parse_input(spec)
        row = json.loads(path.read_text(encoding="utf-8"))
        row["method_label"] = label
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
    fields = ["method", "seed", "jitter_bins", "accuracy", "tius", "source_file"]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in sorted(rows, key=lambda item: (str(item["method_label"]), int(item["seed"]))):
            for level in levels:
                writer.writerow(
                    {
                        "method": row["method_label"],
                        "seed": row["seed"],
                        "jitter_bins": level,
                        "accuracy": row[f"test_circular_jitter_{level}_accuracy"],
                        "tius": row[f"tius_circular_jitter_{level}"],
                        "source_file": row["source_file"],
                    }
                )


def aggregate(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    levels = jitter_levels(rows)
    grouped: dict[str, list[dict[str, object]]] = {}
    for row in rows:
        grouped.setdefault(str(row["method_label"]), []).append(row)
    output = []
    for method, group in sorted(grouped.items()):
        for level in levels:
            acc_values = [float(row[f"test_circular_jitter_{level}_accuracy"]) for row in group]
            tius_values = [float(row[f"tius_circular_jitter_{level}"]) for row in group]
            output.append(
                {
                    "method": method,
                    "jitter_bins": level,
                    "accuracy_mean": statistics.fmean(acc_values),
                    "accuracy_std": statistics.stdev(acc_values) if len(acc_values) > 1 else 0.0,
                    "tius_mean": statistics.fmean(tius_values),
                    "tius_std": statistics.stdev(tius_values) if len(tius_values) > 1 else 0.0,
                    "n": len(acc_values),
                }
            )
    return output


def write_aggregate_csv(rows: list[dict[str, object]], path: Path) -> None:
    fields = ["method", "jitter_bins", "accuracy_mean", "accuracy_std", "tius_mean", "tius_std", "n"]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(aggregate(rows))


def write_markdown(rows: list[dict[str, object]], path: Path) -> None:
    lines = [
        "# Method Circular-Jitter Sweep",
        "",
        "## Method Summary",
        "",
        "| Method | Accuracy AUC | Mean nonzero TIUS | n |",
        "|---|---:|---:|---:|",
    ]
    for row in method_summary(rows):
        lines.append(
            f"| {row['method']} | {float(row['accuracy_auc']):.4f} | "
            f"{float(row['mean_nonzero_tius']):.4f} | {row['n']} |"
        )
    lines.extend(
        [
            "",
            "## Jitter Levels",
            "",
        ]
    )
    lines.extend(
        [
        "| Method | Jitter bins | Accuracy | TIUS | n |",
        "|---|---:|---:|---:|---:|",
        ]
    )
    for row in aggregate(rows):
        lines.append(
            f"| {row['method']} | {row['jitter_bins']} | "
            f"{float(row['accuracy_mean']):.4f} +/- {float(row['accuracy_std']):.4f} | "
            f"{float(row['tius_mean']):.4f} +/- {float(row['tius_std']):.4f} | {row['n']} |"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def method_summary(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    agg = aggregate(rows)
    grouped: dict[str, list[dict[str, object]]] = {}
    for row in agg:
        grouped.setdefault(str(row["method"]), []).append(row)

    output = []
    for method, group in sorted(grouped.items()):
        points = sorted(group, key=lambda item: int(item["jitter_bins"]))
        x = [float(row["jitter_bins"]) for row in points]
        y = [float(row["accuracy_mean"]) for row in points]
        auc = 0.0
        for i in range(1, len(points)):
            auc += (x[i] - x[i - 1]) * (y[i] + y[i - 1]) / 2.0
        auc = auc / max(1.0, x[-1] - x[0])
        nonzero_tius = [float(row["tius_mean"]) for row in points if int(row["jitter_bins"]) > 0]
        output.append(
            {
                "method": method,
                "accuracy_auc": auc,
                "mean_nonzero_tius": statistics.fmean(nonzero_tius),
                "n": points[0]["n"],
            }
        )
    return output


def text(x: float, y: float, value: str, size: int = 13, anchor: str = "middle", weight: str = "400") -> str:
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" '
        f'font-family="Arial, Helvetica, sans-serif" font-size="{size}" '
        f'font-weight="{weight}" fill="#202124">{value}</text>'
    )


def write_svg(
    rows: list[dict[str, object]],
    path: Path,
    title: str,
    chance_accuracy: float,
    chance_label: str,
) -> None:
    agg = aggregate(rows)
    methods = sorted({str(row["method"]) for row in agg})
    levels = sorted({int(row["jitter_bins"]) for row in agg})
    width, height = 920, 560
    left, right, top, bottom = 82, 42, 72, 112
    plot_w = width - left - right
    plot_h = height - top - bottom
    x_max = max(levels)
    y_max = min(1.0, max(0.55, max(float(row["accuracy_mean"] + row["accuracy_std"]) for row in agg) + 0.06))

    def x_pos(level: int) -> float:
        return left + (level / x_max) * plot_w

    def y_pos(value: float) -> float:
        return top + plot_h * (1.0 - value / y_max)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        text(width / 2, 32, title, 20, weight="700"),
        text(width / 2, 55, "Accuracy under rate-preserving circular time jitter", 13),
    ]
    for tick_index in range(0, 7):
        tick = tick_index * y_max / 6
        y = y_pos(tick)
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width - right}" y2="{y:.1f}" stroke="#d7dce2" stroke-width="1"/>')
        parts.append(text(left - 10, y + 4, f"{tick:.2f}", 11, anchor="end"))
    chance_y = y_pos(chance_accuracy)
    parts.append(f'<line x1="{left}" y1="{chance_y:.1f}" x2="{width - right}" y2="{chance_y:.1f}" stroke="#444444" stroke-width="1.3" stroke-dasharray="6 5"/>')
    parts.append(text(width - right - 4, chance_y - 6, chance_label, 11, anchor="end"))
    parts.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{height - bottom}" stroke="#202124" stroke-width="1.4"/>')
    parts.append(f'<line x1="{left}" y1="{height - bottom}" x2="{width - right}" y2="{height - bottom}" stroke="#202124" stroke-width="1.4"/>')
    for level in levels:
        x = x_pos(level)
        parts.append(f'<line x1="{x:.1f}" y1="{height - bottom}" x2="{x:.1f}" y2="{height - bottom + 5}" stroke="#202124" stroke-width="1"/>')
        parts.append(text(x, height - bottom + 24, str(level), 12))

    for idx, method in enumerate(methods):
        color = COLORS[idx % len(COLORS)]
        method_rows = sorted([row for row in agg if row["method"] == method], key=lambda item: int(item["jitter_bins"]))
        line_points = " ".join(
            f"{x_pos(int(row['jitter_bins'])):.1f},{y_pos(float(row['accuracy_mean'])):.1f}" for row in method_rows
        )
        parts.append(f'<polyline points="{line_points}" fill="none" stroke="{color}" stroke-width="3"/>')
        for row in method_rows:
            x = x_pos(int(row["jitter_bins"]))
            y = y_pos(float(row["accuracy_mean"]))
            y_hi = y_pos(min(y_max, float(row["accuracy_mean"]) + float(row["accuracy_std"])))
            y_lo = y_pos(max(0.0, float(row["accuracy_mean"]) - float(row["accuracy_std"])))
            parts.append(f'<line x1="{x:.1f}" y1="{y_hi:.1f}" x2="{x:.1f}" y2="{y_lo:.1f}" stroke="{color}" stroke-width="1.2"/>')
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{color}"/>')

    legend_x = left
    for idx, method in enumerate(methods):
        color = COLORS[idx % len(COLORS)]
        x = legend_x + idx * 150
        parts.append(f'<rect x="{x:.1f}" y="{height - 42}" width="15" height="15" fill="{color}" rx="2"/>')
        parts.append(text(x + 22, height - 30, method, 12, anchor="start"))
    parts.append(text(width / 2, height - 76, "Maximum circular jitter shift (time bins)", 14, weight="700"))
    parts.append(text(22, top + plot_h / 2, "Accuracy", 14, weight="700").replace("<text", '<text transform="rotate(-90 22 260)"', 1))
    parts.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("inputs", nargs="+", help="Inputs as method_label=path.")
    parser.add_argument("--long-csv", type=Path, required=True)
    parser.add_argument("--aggregate-csv", type=Path, required=True)
    parser.add_argument("--md", type=Path, required=True)
    parser.add_argument("--svg", type=Path)
    parser.add_argument("--title", default="Temporal-SHD method robustness")
    parser.add_argument("--chance-accuracy", type=float, default=0.05)
    parser.add_argument("--chance-label", default="20-class chance")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    rows = load_rows(args.inputs)
    write_long_csv(rows, args.long_csv)
    write_aggregate_csv(rows, args.aggregate_csv)
    write_markdown(rows, args.md)
    if args.svg is not None:
        write_svg(rows, args.svg, args.title, args.chance_accuracy, args.chance_label)
    print(f"rows={len(rows)}")
    print(f"long_csv={args.long_csv}")
    print(f"aggregate_csv={args.aggregate_csv}")
    print(f"md={args.md}")
    if args.svg is not None:
        print(f"svg={args.svg}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
