#!/usr/bin/env python
"""Summarize the Fig. 5 best-weight confirmation after syncing JSON outputs."""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics as stats
from pathlib import Path


JITTER_LEVELS = [0, 1, 2, 4, 8, 16, 32]


def load_jsons(paths: list[Path]) -> list[dict[str, object]]:
    rows = []
    for path in paths:
        if path.exists():
            row = json.loads(path.read_text(encoding="utf-8"))
            row["_source"] = str(path)
            rows.append(row)
    return rows


def auc(row: dict[str, object]) -> float:
    points = [(level, float(row[f"test_circular_jitter_{level}_accuracy"])) for level in JITTER_LEVELS]
    area = 0.0
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        area += (x1 - x0) * (y0 + y1) / 2.0
    return area / (JITTER_LEVELS[-1] - JITTER_LEVELS[0])


def mean_nonzero_tius(row: dict[str, object]) -> float:
    return stats.fmean(float(row[f"tius_circular_jitter_{level}"]) for level in JITTER_LEVELS if level != 0)


def summarize(label: str, rows: list[dict[str, object]]) -> dict[str, object]:
    clean = [float(r["test_accuracy"]) for r in rows]
    shuffle = [float(r["test_shuffle_accuracy"]) for r in rows]
    reverse = [float(r["test_reverse_accuracy"]) for r in rows]
    aucs = [auc(r) for r in rows]
    tius = [mean_nonzero_tius(r) for r in rows]
    spike = [float(r["test_spike_rate"]) for r in rows]
    ece = [float(r["test_ece"]) for r in rows]
    seeds = [int(r["seed"]) for r in rows]
    return {
        "label": label,
        "n": len(rows),
        "seeds": ",".join(str(s) for s in sorted(seeds)),
        "clean_mean": stats.fmean(clean),
        "clean_std": stats.stdev(clean) if len(clean) > 1 else 0.0,
        "shuffle_mean": stats.fmean(shuffle),
        "reverse_mean": stats.fmean(reverse),
        "accuracy_auc": stats.fmean(aucs),
        "accuracy_auc_std": stats.stdev(aucs) if len(aucs) > 1 else 0.0,
        "mean_nonzero_tius": stats.fmean(tius),
        "spike_rate": stats.fmean(spike),
        "ece": stats.fmean(ece),
    }


def fmt_mean(row: dict[str, object], key: str, std_key: str | None = None) -> str:
    if std_key is None:
        return f"{float(row[key]):.4f}"
    return f"{float(row[key]):.4f} +/- {float(row[std_key]):.4f}"


def write_outputs(rows: list[dict[str, object]], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "label",
        "n",
        "seeds",
        "clean_mean",
        "clean_std",
        "shuffle_mean",
        "reverse_mean",
        "accuracy_auc",
        "accuracy_auc_std",
        "mean_nonzero_tius",
        "spike_rate",
        "ece",
    ]
    csv_path = output_dir / "fig5_best_weight_confirmation_summary.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    by_label = {str(row["label"]): row for row in rows}
    best = by_label["combined_cw0p05_ce0p002_8seed"]
    ce = by_label["CE_8seed"]
    jitter = by_label["jitter_aug_8seed"]
    no_counter = by_label["CTC_no_counter_8seed"]

    readout = [
        "# Fig. 5 Best-Weight Confirmation Summary",
        "",
        "This summary combines the original story-stress seeds `0-2` with the Fig. 5 confirmation seeds `3-7` for `combined_cw0p05_ce0p002`.",
        "",
        "| Condition | n | Seeds | Clean | AUC | Mean nonzero TIUS | Spike rate | ECE |",
        "|---|---:|---|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        readout.append(
            f"| {row['label']} | {row['n']} | {row['seeds']} | "
            f"{fmt_mean(row, 'clean_mean', 'clean_std')} | "
            f"{fmt_mean(row, 'accuracy_auc', 'accuracy_auc_std')} | "
            f"{fmt_mean(row, 'mean_nonzero_tius')} | {fmt_mean(row, 'spike_rate')} | {fmt_mean(row, 'ece')} |"
        )

    readout += [
        "",
        "## Delta Readout",
        "",
        f"- combined 8-seed AUC minus CE 8-seed AUC: `{float(best['accuracy_auc']) - float(ce['accuracy_auc']):+.4f}`",
        f"- combined 8-seed AUC minus jitter_aug 8-seed AUC: `{float(best['accuracy_auc']) - float(jitter['accuracy_auc']):+.4f}`",
        f"- combined 8-seed AUC minus CTC_no_counter 8-seed AUC: `{float(best['accuracy_auc']) - float(no_counter['accuracy_auc']):+.4f}`",
        "",
        "Interpretation rule: promote the combined weight only as a stronger mechanism lead if the eight-seed AUC remains clearly above CE/jitter_aug and competitive with or above CTC_no_counter. Otherwise, keep Fig. 5 as a claim-sieve.",
        "",
    ]
    (output_dir / "fig5_best_weight_confirmation_summary.md").write_text("\n".join(readout), encoding="utf-8")
    print(output_dir / "fig5_best_weight_confirmation_summary.md")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--synced-root", type=Path, default=Path("results/autodl_5090/fig5_best_weight_confirmation_20260520"))
    parser.add_argument("--output-dir", type=Path, default=Path("results/autodl_5090/fig5_best_weight_confirmation_20260520/summaries"))
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    story_paths = sorted(Path("results/autodl_5090/story_stress_sprint_20260520/runs/temporal_shd_ctc_weight_sweep").glob("*combined_cw0p05_ce0p002_seed*.json"))
    new_paths = sorted((args.synced_root / "runs/temporal_shd_best_weight").glob("*combined_cw0p05_ce0p002_seed*.json"))
    combined_rows = load_jsons(story_paths + new_paths)
    if len(combined_rows) != 8:
        raise SystemExit(f"expected 8 combined rows, found {len(combined_rows)}")

    def existing_rows(patterns: list[str]) -> list[dict[str, object]]:
        rows: list[dict[str, object]] = []
        for pattern in patterns:
            rows.extend(load_jsons(sorted(Path(".").glob(pattern))))
        if len(rows) != 8:
            raise SystemExit(f"expected 8 rows for {patterns}, found {len(rows)}")
        return rows

    ce_rows = existing_rows([
        "results/autodl_5090/temporal_shd/h512_blockA_30ep/temporal_shd_ce_reclif_h512_30ep_fulljitter_seed*.json",
        "results/autodl_5090/evidence_sprint_20260519/temporal_shd_seed_extension/temporal_shd_seedext_CE_reclif_h512_30ep_seed*.json",
    ])
    jitter_rows = existing_rows([
        "results/autodl_5090/temporal_shd/h512_blockA_30ep/temporal_shd_jitter_aug_nospike_reclif_h512_30ep_fulljitter_seed*.json",
        "results/autodl_5090/evidence_sprint_20260519/temporal_shd_seed_extension/temporal_shd_seedext_jitter_aug_reclif_h512_30ep_seed*.json",
    ])
    no_counter_rows = existing_rows([
        "results/autodl_5090/evidence_sprint_20260519/temporal_shd_ctc_ablation/temporal_shd_ablation_CTC_no_counter_reclif_h512_30ep_seed*.json",
        "results/autodl_5090/evidence_sprint_20260519/temporal_shd_ctc_ablation_extension/temporal_shd_ablation_ext_CTC_no_counter_reclif_h512_30ep_seed*.json",
    ])

    output_rows = [
        summarize("combined_cw0p05_ce0p002_8seed", combined_rows),
        summarize("CE_8seed", ce_rows),
        summarize("jitter_aug_8seed", jitter_rows),
        summarize("CTC_no_counter_8seed", no_counter_rows),
    ]
    write_outputs(output_rows, args.output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
