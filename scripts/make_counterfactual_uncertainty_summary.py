#!/usr/bin/env python3
"""Bootstrap uncertainty for existing count-preserving jitter curves (NC-E4)."""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
JITTER_RE = re.compile(r"test_circular_jitter_(\d+)_accuracy")


GROUPS = {
    "classic_shd_reclif": {
        "label": "Classic SHD / RecurrentLIFSNN",
        "glob": "results/autodl_v100/shd_classic/shd_classic_reclif_seed*_h256_20ep.json",
    },
    "temporal_shd_reclif": {
        "label": "Temporal-SHD / RecurrentLIFSNN",
        "glob": "results/autodl_v100/temporal_shd/bestval_jitter_sweep/*.json",
    },
    "ssc_reclif": {
        "label": "SSC / RecurrentLIFSNN",
        "glob": "results/autodl_5090/evidence_sprint_20260519/ssc_norm_audit/*reclif*.json",
    },
    "ssc_gru": {
        "label": "SSC / TemporalGRU",
        "glob": "results/autodl_5090/evidence_sprint_20260519/ssc_norm_audit/*gru*.json",
    },
}


def load_rows(pattern: str) -> list[dict[str, object]]:
    rows = []
    for path in sorted(ROOT.glob(pattern)):
        row = json.loads(path.read_text(encoding="utf-8"))
        row["source_file"] = str(path)
        rows.append(row)
    return rows


def jitter_levels(rows: list[dict[str, object]]) -> list[int]:
    levels = set()
    for row in rows:
        for key in row:
            match = JITTER_RE.fullmatch(str(key))
            if match:
                levels.add(int(match.group(1)))
    return sorted(levels)


def curve_stats(rows: list[dict[str, object]]) -> dict[str, float | str | int]:
    levels = jitter_levels(rows)
    chance = 1.0 / int(rows[0]["num_classes"])
    clean = float(np.mean([float(row["test_accuracy"]) for row in rows]))
    shuffle = float(np.mean([float(row["test_shuffle_accuracy"]) for row in rows]))
    tius_shuffle = float(np.mean([float(row["tius_shuffle"]) for row in rows]))
    points = [(level, float(np.mean([float(row[f"test_circular_jitter_{level}_accuracy"]) for row in rows]))) for level in levels]
    auc = jitter_auc(points)
    j50_first = estimate_j50_first_crossing(points, clean, chance)
    j50 = estimate_j50_monotone_envelope(points, clean, chance)
    return {
        "n": len(rows),
        "chance": chance,
        "clean": clean,
        "shuffle": shuffle,
        "tius_shuffle": tius_shuffle,
        "jitter_auc": auc,
        "j50": j50,
        "j50_first_crossing": j50_first,
        "max_level": max(levels) if levels else 0,
    }


def jitter_auc(points: list[tuple[int, float]]) -> float:
    if len(points) < 2:
        return 0.0
    points = sorted(points)
    area = 0.0
    for (x0, y0), (x1, y1) in zip(points[:-1], points[1:]):
        area += (x1 - x0) * (y0 + y1) / 2.0
    return area / max(1.0, points[-1][0] - points[0][0])


def estimate_j50_first_crossing(points: list[tuple[int, float]], clean: float, chance: float) -> float:
    if not points:
        return float("nan")
    target = chance + 0.5 * max(0.0, clean - chance)
    points = sorted(points)
    if points[0][1] <= target:
        return float(points[0][0])
    for (x0, y0), (x1, y1) in zip(points[:-1], points[1:]):
        if y1 <= target:
            if abs(y1 - y0) < 1e-8:
                return float(x1)
            frac = (target - y0) / (y1 - y0)
            return float(x0 + frac * (x1 - x0))
    return float(points[-1][0] + 1)


def estimate_j50_monotone_envelope(points: list[tuple[int, float]], clean: float, chance: float) -> float:
    """Conservative half-margin radius after applying the monotone envelope.

    The envelope follows the formal manuscript definition:
    rho_down(r) = sup_{s >= r} rho(s). We then interpolate on the envelope
    curve where it first falls below 1/2. If no crossing occurs, return max+1,
    matching the previous descriptive convention.
    """
    if not points:
        return float("nan")
    if clean <= chance:
        return float("nan")
    points = sorted(points)
    rhos = []
    denom = clean - chance
    for level, acc in points:
        rhos.append((float(level), (float(acc) - chance) / denom))

    env_reversed: list[tuple[float, float]] = []
    running = -float("inf")
    for level, rho in reversed(rhos):
        running = max(running, rho)
        env_reversed.append((level, running))
    env = list(reversed(env_reversed))

    target = 0.5
    if env[0][1] <= target:
        return env[0][0]
    for (x0, y0), (x1, y1) in zip(env[:-1], env[1:]):
        if y1 <= target:
            if abs(y1 - y0) < 1e-8:
                return float(x1)
            frac = (target - y0) / (y1 - y0)
            return float(x0 + frac * (x1 - x0))
    return float(env[-1][0] + 1)


def bootstrap(rows: list[dict[str, object]], draws: int, seed: int) -> dict[str, tuple[float, float, float]]:
    rng = np.random.default_rng(seed)
    metrics = {"clean": [], "shuffle": [], "tius_shuffle": [], "jitter_auc": [], "j50": [], "j50_first_crossing": []}
    n = len(rows)
    for _ in range(draws):
        sample = [rows[int(i)] for i in rng.integers(0, n, size=n)]
        stats = curve_stats(sample)
        for key in metrics:
            metrics[key].append(float(stats[key]))
    out = {}
    for key, values in metrics.items():
        arr = np.asarray(values, dtype=float)
        out[key] = (float(np.mean(arr)), float(np.quantile(arr, 0.025)), float(np.quantile(arr, 0.975)))
    return out


def write_outputs(output_dir: Path, draws: int, seed: int) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    rows_out = []
    for group_id, spec in GROUPS.items():
        rows = load_rows(str(spec["glob"]))
        if not rows:
            continue
        stats = curve_stats(rows)
        boot = bootstrap(rows, draws=draws, seed=seed)
        row = {
            "group_id": group_id,
            "label": spec["label"],
            "n": stats["n"],
            "chance": stats["chance"],
            "clean_mean": stats["clean"],
            "clean_ci_low": boot["clean"][1],
            "clean_ci_high": boot["clean"][2],
            "shuffle_mean": stats["shuffle"],
            "shuffle_ci_low": boot["shuffle"][1],
            "shuffle_ci_high": boot["shuffle"][2],
            "tius_shuffle_mean": stats["tius_shuffle"],
            "tius_shuffle_ci_low": boot["tius_shuffle"][1],
            "tius_shuffle_ci_high": boot["tius_shuffle"][2],
            "jitter_auc_mean": stats["jitter_auc"],
            "jitter_auc_ci_low": boot["jitter_auc"][1],
            "jitter_auc_ci_high": boot["jitter_auc"][2],
            "j50_mean": stats["j50"],
            "j50_ci_low": boot["j50"][1],
            "j50_ci_high": boot["j50"][2],
            "j50_first_crossing": stats["j50_first_crossing"],
            "j50_first_crossing_ci_low": boot["j50_first_crossing"][1],
            "j50_first_crossing_ci_high": boot["j50_first_crossing"][2],
            "j50_method": "monotone_envelope",
            "source_glob": spec["glob"],
        }
        rows_out.append(row)
    write_csv(output_dir / "counterfactual_uncertainty_summary.csv", rows_out)
    write_markdown(output_dir / "counterfactual_uncertainty_summary.md", rows_out)


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    fields = list(rows[0].keys()) if rows else []
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def ci_text(row: dict[str, object], prefix: str) -> str:
    return f"{float(row[prefix + '_mean']):.4f} [{float(row[prefix + '_ci_low']):.4f}, {float(row[prefix + '_ci_high']):.4f}]"


def write_markdown(path: Path, rows: list[dict[str, object]]) -> None:
    lines = [
        "# NC-E4 Counterfactual Uncertainty Summary",
        "",
        "Bootstrap resamples seed-level runs with replacement. The J50 value is the",
        "interpolated jitter radius at which the conservative monotone envelope of",
        "the normalized clean-over-chance margin reaches one half. The comparison",
        "column records the old first-crossing value; `max+1` means the observed",
        "curve did not cross within tested radii.",
        "",
        "| Group | n | Clean | Shuffle | TIUS shuffle | Jitter AUC | J50 envelope | Old first-crossing J50 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            f"| {row['label']} | {row['n']} | {ci_text(row, 'clean')} | "
            f"{ci_text(row, 'shuffle')} | {ci_text(row, 'tius_shuffle')} | "
            f"{ci_text(row, 'jitter_auc')} | {ci_text(row, 'j50')} | "
            f"{float(row['j50_first_crossing']):.4f} "
            f"[{float(row['j50_first_crossing_ci_low']):.4f}, {float(row['j50_first_crossing_ci_high']):.4f}] |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results/analysis/counterfactual_uncertainty_20260521")
    parser.add_argument("--draws", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=20260521)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    write_outputs(args.output_dir, args.draws, args.seed)
    print(args.output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
