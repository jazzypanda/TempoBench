#!/usr/bin/env python3
"""Collect NC-E1/NC-E5 gate results into manuscript tables."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = sorted({key for row in rows for key in row})
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def f(row: dict[str, str], key: str, default: float = 0.0) -> float:
    try:
        return float(row.get(key, default))
    except Exception:
        return default


def i(row: dict[str, str], key: str, default: int = 0) -> int:
    try:
        return int(float(row.get(key, default)))
    except Exception:
        return default


def fmt_ci(mean: float, ci: float, n: int) -> str:
    if n <= 1:
        return f"{mean:.4f}"
    return f"{mean:.4f} +/- {ci:.4f}"


def manuscript_action(dataset: str, r_count: float) -> str:
    if dataset in {"classic_shd", "dvsgesture_t20_binary"} and r_count > 0.25:
        return "shortcut-heavy boundary confirmed"
    if r_count <= 0.10:
        return "green: timing-dominant language allowed"
    if r_count <= 0.25:
        return "yellow: write count-limited but timing-sensitive"
    return "red: rewrite regime label"


def collect_count(count_root: Path) -> list[dict[str, object]]:
    rows = []
    for sub in ["classical", "neural"]:
        rows.extend(read_csv(count_root / sub / "summary_by_config.csv"))
    candidates = [
        row
        for row in rows
        if row.get("phase") != "pilot" and row.get("test_accuracy_mean") not in {"", None}
    ]
    best: dict[str, dict[str, str]] = {}
    for row in candidates:
        dataset = row["dataset"]
        if dataset not in best or f(row, "val_accuracy_mean") > f(best[dataset], "val_accuracy_mean"):
            best[dataset] = row
    out = []
    for dataset in sorted(best):
        row = best[dataset]
        out.append(
            {
                "Dataset/protocol": row.get("dataset_label", dataset),
                "Classes": "",
                "Chance": f"{f(row, 'chance'):.4f}",
                "Temporal reference": row.get("temporal_reference", ""),
                "Temporal clean": f"{f(row, 'temporal_clean'):.4f}",
                "Count model family": f"{row.get('model_family', '')}/{row.get('model', '')}",
                "Count transform": row.get("count_transform", ""),
                "Val acc": fmt_ci(f(row, "val_accuracy_mean"), f(row, "val_accuracy_ci95"), i(row, "n")),
                "Test acc": fmt_ci(f(row, "test_accuracy_mean"), f(row, "test_accuracy_ci95"), i(row, "n")),
                "Balanced acc": fmt_ci(f(row, "balanced_accuracy_mean"), f(row, "balanced_accuracy_ci95"), i(row, "n")),
                "n": i(row, "n"),
                "R_count": f"{f(row, 'r_count'):.3f}",
                "Selection rule": "validation-selected; pilot excluded",
                "Artifact path": str(count_root),
                "Manuscript action": manuscript_action(dataset, f(row, "r_count")),
            }
        )
    return out


def write_count_markdown(path: Path, rows: list[dict[str, object]]) -> None:
    lines = [
        "# Count-Ceiling Audit Table",
        "",
        "Frozen decision rules were registered before launch. The result rows below",
        "exclude pilot neural configurations and choose one count-only ceiling per",
        "dataset by validation accuracy only.",
        "",
        "| Dataset/protocol | Chance | Temporal reference | Temporal clean | Count model | Transform | n | Val acc | Test acc | Balanced acc | R_count | Manuscript action |",
        "|---|---:|---|---:|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for row in rows:
        lines.append(
            "| "
            + " | ".join(
                [
                    str(row["Dataset/protocol"]),
                    str(row["Chance"]),
                    str(row["Temporal reference"]),
                    str(row["Temporal clean"]),
                    str(row["Count model family"]),
                    str(row["Count transform"]),
                    str(row["n"]),
                    str(row["Val acc"]),
                    str(row["Test acc"]),
                    str(row["Balanced acc"]),
                    str(row["R_count"]),
                    str(row["Manuscript action"]),
                ]
            )
            + " |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def collect_ladder(ladder_root: Path) -> list[dict[str, object]]:
    rows = read_csv(ladder_root / "temporal_resolution_ladder_summary.csv")
    out = []
    for row in rows:
        out.append(
            {
                "Dataset": row.get("dataset_label", row.get("dataset", "")),
                "Blocks": i(row, "blocks"),
                "n": i(row, "n"),
                "Chance": f"{f(row, 'chance'):.4f}",
                "Temporal clean": f"{f(row, 'temporal_clean'):.4f}",
                "Test acc": fmt_ci(f(row, "test_accuracy_mean"), f(row, "test_accuracy_ci95"), i(row, "n")),
                "Balanced acc": fmt_ci(f(row, "balanced_accuracy_mean"), f(row, "balanced_accuracy_ci95"), i(row, "n")),
                "R_block": fmt_ci(f(row, "r_block_mean"), f(row, "r_block_ci95"), i(row, "n")),
                "Interpretation": ladder_action(i(row, "blocks"), f(row, "r_block_mean")),
                "Artifact path": str(ladder_root),
            }
        )
    return out


def collect_seed_balance(seed_root: Path) -> list[dict[str, object]]:
    rows = []
    for path in sorted(seed_root.glob("*.json")):
        if path.name == "done.json":
            continue
        try:
            rows.append(read_json(path))
        except Exception:
            continue
    return summarize_json_runs(rows, seed_root)


def collect_nmnist(nmnist_root: Path) -> list[dict[str, object]]:
    rows = []
    for path in sorted(nmnist_root.glob("*.json")):
        if path.name == "done.json":
            continue
        try:
            rows.append(read_json(path))
        except Exception:
            continue
    return summarize_json_runs(rows, nmnist_root)


def read_json(path: Path) -> dict[str, object]:
    import json

    row = json.loads(path.read_text(encoding="utf-8"))
    row["source_file"] = str(path)
    return row


def summarize_json_runs(rows: list[dict[str, object]], root: Path) -> list[dict[str, object]]:
    groups: dict[str, list[dict[str, object]]] = {}
    for row in rows:
        groups.setdefault(str(row.get("model", "unknown")), []).append(row)
    out = []
    for model, group in sorted(groups.items()):
        clean = [float(row["test_accuracy"]) for row in group]
        shuffle = [float(row["test_shuffle_accuracy"]) for row in group]
        reverse = [float(row.get("test_reverse_accuracy", 0.0)) for row in group]
        tius = [float(row.get("tius_shuffle", 0.0)) for row in group]
        out.append(
            {
                "Dataset": group[0].get("dataset_name", ""),
                "Model": model,
                "Seeds": ",".join(str(int(row["seed"])) for row in group if "seed" in row),
                "n": len(group),
                "Clean": mean_ci_text(clean),
                "Shuffle": mean_ci_text(shuffle),
                "Reverse": mean_ci_text(reverse),
                "TIUS shuffle": mean_ci_text(tius),
                "Artifact path": str(root),
            }
        )
    return out


def mean_ci_text(values: list[float]) -> str:
    if not values:
        return ""
    import math
    import numpy as np

    mean = float(np.mean(values))
    if len(values) <= 1:
        return f"{mean:.4f}"
    std = float(np.std(values, ddof=1))
    ci = 1.96 * std / math.sqrt(len(values))
    return f"{mean:.4f} +/- {ci:.4f}"


def ladder_action(blocks: int, r_block: float) -> str:
    if r_block >= 0.90:
        return "coarse envelope nearly sufficient; avoid precise-timing claim"
    if r_block >= 0.70:
        return "coarse envelope recovers much but not all utility"
    if r_block <= 0.30:
        return "too coarse; temporal resolution still needed"
    return "partial recovery; use temporal-resolution language"


def write_ladder_markdown(path: Path, rows: list[dict[str, object]]) -> None:
    lines = [
        "# Temporal-Resolution Ladder Table",
        "",
        "NC-E5 asks whether timing utility is recoverable from coarse temporal",
        "envelopes. Block-count classifiers see no within-block order.",
        "",
        "| Dataset | Blocks | n | Chance | Temporal clean | Test acc | Balanced acc | R_block | Interpretation |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for row in rows:
        lines.append(
            "| "
            + " | ".join(
                [
                    str(row["Dataset"]),
                    str(row["Blocks"]),
                    str(row["n"]),
                    str(row["Chance"]),
                    str(row["Temporal clean"]),
                    str(row["Test acc"]),
                    str(row["Balanced acc"]),
                    str(row["R_block"]),
                    str(row["Interpretation"]),
                ]
            )
            + " |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count-root", type=Path, default=ROOT / "results/autodl_5090_2/neuro_count_ceiling_20260521")
    parser.add_argument("--ladder-root", type=Path, default=ROOT / "results/autodl_5090_2/temporal_resolution_ladder_20260521")
    parser.add_argument("--seed-root", type=Path, default=ROOT / "results/autodl_5090_2/ssc_seed_balance_20260521")
    parser.add_argument("--nmnist-root", type=Path, default=ROOT / "results/autodl_5090_2/nmnist_timing_screen_20260521")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    count_rows = collect_count(args.count_root)
    if count_rows:
        write_csv(ROOT / "paper/tables/count_ceiling_audit_table.csv", count_rows)
        write_count_markdown(ROOT / "paper/tables/count_ceiling_audit_table.md", count_rows)
    ladder_rows = collect_ladder(args.ladder_root)
    if ladder_rows:
        write_csv(ROOT / "paper/tables/temporal_resolution_ladder_table.csv", ladder_rows)
        write_ladder_markdown(ROOT / "paper/tables/temporal_resolution_ladder_table.md", ladder_rows)
    seed_rows = collect_seed_balance(args.seed_root)
    if seed_rows:
        write_csv(ROOT / "paper/tables/ssc_seed_balance_table.csv", seed_rows)
        write_simple_markdown(ROOT / "paper/tables/ssc_seed_balance_table.md", "SSC Seed Balance Table", seed_rows)
    nmnist_rows = collect_nmnist(args.nmnist_root)
    if nmnist_rows:
        write_csv(ROOT / "paper/tables/nmnist_timing_screen_table.csv", nmnist_rows)
        write_simple_markdown(ROOT / "paper/tables/nmnist_timing_screen_table.md", "N-MNIST Timing Screen Table", nmnist_rows)
    print(f"count_rows={len(count_rows)} ladder_rows={len(ladder_rows)} seed_rows={len(seed_rows)} nmnist_rows={len(nmnist_rows)}")
    return 0


def write_simple_markdown(path: Path, title: str, rows: list[dict[str, object]]) -> None:
    if not rows:
        return
    fields = [key for key in rows[0].keys() if key != "Artifact path"]
    lines = [f"# {title}", "", "| " + " | ".join(fields) + " |", "|" + "|".join(["---"] * len(fields)) + "|"]
    for row in rows:
        lines.append("| " + " | ".join(str(row.get(field, "")) for field in fields) + " |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
