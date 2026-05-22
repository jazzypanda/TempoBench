#!/usr/bin/env python3
"""Generate asset-freeze manuscript figures.

This script writes a new figure set under ``figures/asset_freeze`` and leaves
the older exploratory/final_paper figures untouched.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import patches


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "asset_freeze"


COLORS = {
    "chance": "#9AA1A9",
    "count": "#2F6F9F",
    "temporal": "#2F8F83",
    "shuffle": "#C75C3A",
    "jitter": "#B9473D",
    "classic": "#4C78A8",
    "temporal_shd": "#2F8F83",
    "ssc": "#7A6AAE",
    "dvs": "#B05D3B",
    "grid": "#D9DEE3",
    "text": "#202124",
    "light": "#F3F5F7",
}


def setup_style() -> None:
    mpl.rcParams.update(
        {
            "figure.dpi": 150,
            "savefig.dpi": 450,
            "font.family": "DejaVu Sans",
            "font.size": 8.2,
            "axes.titlesize": 9.5,
            "axes.labelsize": 8.4,
            "xtick.labelsize": 7.4,
            "ytick.labelsize": 7.4,
            "legend.fontsize": 7.2,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.linewidth": 0.8,
            "xtick.major.width": 0.7,
            "ytick.major.width": 0.7,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
        }
    )


def save(fig: mpl.figure.Figure, stem: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT / f"{stem}.{ext}", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def panel(ax: mpl.axes.Axes, label: str, x: float = -0.11, y: float = 1.08) -> None:
    if len(label) == 1 and label.isalpha():
        label = f"({label.lower()})"
    ax.text(
        x,
        y,
        label,
        transform=ax.transAxes,
        fontsize=10.5,
        fontweight="bold",
        ha="left",
        va="top",
        color=COLORS["text"],
    )


def parse_pm(value: str | float | int) -> tuple[float, float]:
    if isinstance(value, (float, int)):
        return float(value), 0.0
    m = re.match(r"\s*([-+0-9.]+)\s*\+/-\s*([-+0-9.]+)", str(value))
    if m:
        return float(m.group(1)), float(m.group(2))
    return float(value), 0.0


@dataclass
class RegimeRow:
    dataset: str
    label: str
    chance: float
    count: float
    count_sd: float
    clean: float
    shuffle: float
    shuffle_sd: float
    color: str

    @property
    def r_count(self) -> float:
        return (self.count - self.chance) / (self.clean - self.chance)

    @property
    def r_shuffle(self) -> float:
        return (self.shuffle - self.chance) / (self.clean - self.chance)

    @property
    def tius_shuffle(self) -> float:
        return 1.0 - self.r_shuffle


def load_regime_rows() -> list[RegimeRow]:
    count = pd.read_csv(ROOT / "paper/tables/count_ceiling_audit_table.csv")
    old = pd.read_csv(ROOT / "paper/tables/shortcut_audit_table.csv")
    old_map = {r["dataset"]: r for _, r in old.iterrows()}
    rows: list[RegimeRow] = []
    meta = {
        "Classic SHD": ("Classic SHD", 0.05, COLORS["classic"]),
        "Temporal-SHD": ("Temporal-SHD", 0.05, COLORS["temporal_shd"]),
        "SSC": ("SSC", 1.0 / 35.0, COLORS["ssc"]),
        # The NC-E1 CSV records a non-binary chance value for this row, but the
        # manuscript protocol is binary; keep this explicit until source-map QA.
        "DVS-Gesture binary T20/s4": ("DVS-Gesture", 0.5, COLORS["dvs"]),
    }
    shuffle_fallback = {
        "SSC": (0.0303, 0.0023),
    }
    for _, r in count.iterrows():
        key = r["Dataset/protocol"]
        label, chance, color = meta[key]
        count_mean, count_sd = parse_pm(r["Test acc"])
        clean = float(r["Temporal clean"])
        if label in old_map:
            shuffle = float(old_map[label]["temporal_shuffle"])
            shuffle_sd = 0.0
        elif key in old_map:
            shuffle = float(old_map[key]["temporal_shuffle"])
            shuffle_sd = 0.0
        elif label == "DVS-Gesture" and "DVS-Gesture binary" in old_map:
            shuffle = float(old_map["DVS-Gesture binary"]["temporal_shuffle"])
            shuffle_sd = 0.0
        else:
            shuffle, shuffle_sd = shuffle_fallback[label]
        rows.append(
            RegimeRow(
                dataset=key,
                label=label,
                chance=chance,
                count=count_mean,
                count_sd=count_sd,
                clean=clean,
                shuffle=shuffle,
                shuffle_sd=shuffle_sd,
                color=color,
            )
        )
    order = ["Classic SHD", "Temporal-SHD", "SSC", "DVS-Gesture"]
    return sorted(rows, key=lambda x: order.index(x.label))


def fig04_regime_map() -> None:
    rows = load_regime_rows()
    fig = plt.figure(figsize=(7.4, 5.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.35, 1.0], width_ratios=[1.35, 1.0], hspace=0.42, wspace=0.32)
    ax_a = fig.add_subplot(gs[0, :])
    ax_b = fig.add_subplot(gs[1, 0])
    ax_c = fig.add_subplot(gs[1, 1])

    panel(ax_a, "A", x=-0.045, y=1.08)
    y = np.arange(len(rows))
    for i, row in enumerate(rows):
        ax_a.hlines(i, row.chance, row.clean, color="#D5DADF", lw=8, zorder=0)
        ax_a.plot(row.chance, i, marker="|", color=COLORS["chance"], ms=17, mew=1.8, zorder=3)
        ax_a.errorbar(row.count, i - 0.07, xerr=row.count_sd, fmt="o", color=COLORS["count"], ms=5, capsize=2, zorder=4)
        ax_a.plot(row.clean, i + 0.07, "o", color=COLORS["temporal"], ms=5.2, zorder=4)
        ax_a.plot(row.shuffle, i + 0.07, "o", color=COLORS["shuffle"], ms=5.2, zorder=4)
        ax_a.plot([row.shuffle, row.clean], [i + 0.07, i + 0.07], color=COLORS["shuffle"], lw=1.5, zorder=2)
        ax_a.text(0.86, i, f"R_count={row.r_count:.2f}", va="center", ha="right", fontsize=7.3, color=row.color)
    ax_a.set_yticks(y, [r.label for r in rows])
    ax_a.invert_yaxis()
    ax_a.set_xlim(0, 0.9)
    ax_a.set_xlabel("test accuracy")
    ax_a.grid(axis="x", color=COLORS["grid"], lw=0.6, alpha=0.8)
    handles = [
        mpl.lines.Line2D([], [], marker="|", color=COLORS["chance"], linestyle="", ms=13, mew=1.8, label="chance"),
        mpl.lines.Line2D([], [], marker="o", color=COLORS["count"], linestyle="", label="count ceiling"),
        mpl.lines.Line2D([], [], marker="o", color=COLORS["temporal"], linestyle="", label="temporal clean"),
        mpl.lines.Line2D([], [], marker="o", color=COLORS["shuffle"], linestyle="-", label="temporal shuffle"),
    ]
    ax_a.legend(handles=handles, frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.50, 1.10))

    panel(ax_b, "B", x=-0.13, y=1.12)
    ax_b.add_patch(patches.Rectangle((0, 0), 0.1, 0.15, color="#E8F2EF", zorder=0))
    ax_b.add_patch(patches.Rectangle((0.45, 0.45), 0.65, 0.65, color="#F6E9E4", zorder=0))
    ax_b.axvline(0.1, color="#B8C0C8", ls="--", lw=0.9)
    ax_b.axhline(0.15, color="#B8C0C8", ls="--", lw=0.9)
    point_map = {row.label: (row.r_count, row.r_shuffle, row.color) for row in rows}
    for row in rows:
        ax_b.scatter(row.r_count, row.r_shuffle, s=56, color=row.color, edgecolor="white", linewidth=0.8, zorder=3)
    ax_b.text(
        point_map["Classic SHD"][0] + 0.035,
        point_map["Classic SHD"][1] + 0.03,
        "Classic SHD",
        fontsize=7.2,
        color=COLORS["text"],
        ha="left",
    )
    ax_b.annotate(
        "DVS-Gesture",
        xy=point_map["DVS-Gesture"][:2],
        xytext=(0.74, 0.76),
        textcoords="data",
        arrowprops=dict(arrowstyle="-", color="#8B959E", lw=0.6),
        fontsize=7.0,
        ha="left",
        va="center",
        color=COLORS["text"],
    )
    ax_b.annotate(
        "Temporal-SHD",
        xy=point_map["Temporal-SHD"][:2],
        xytext=(0.18, 0.075),
        textcoords="data",
        arrowprops=dict(arrowstyle="-", color="#8B959E", lw=0.6),
        fontsize=7.0,
        ha="left",
        va="center",
        color=COLORS["text"],
    )
    ax_b.annotate(
        "SSC",
        xy=point_map["SSC"][:2],
        xytext=(0.18, 0.018),
        textcoords="data",
        arrowprops=dict(arrowstyle="-", color="#8B959E", lw=0.6),
        fontsize=7.0,
        ha="left",
        va="center",
        color=COLORS["text"],
    )
    ax_b.set_xlim(-0.04, 1.08)
    ax_b.set_ylim(-0.04, 1.06)
    ax_b.set_xlabel("count sufficiency ratio, R_count")
    ax_b.set_ylabel("shuffle retention ratio")
    ax_b.grid(color=COLORS["grid"], lw=0.5, alpha=0.7)
    ax_b.text(0.02, 0.24, "timing-\ndominant", fontsize=7, color="#47685F")
    ax_b.text(0.48, 0.55, "shortcut-\nheavy", fontsize=7, color="#7C4D3B")

    panel(ax_c, "C", x=-0.16, y=1.12)
    ax_c.set_xlim(0, 1.0)
    ax_c.set_ylim(-0.55, len(rows) - 0.45)
    y_sig = np.arange(len(rows))
    ax_c.set_yticks(y_sig, [r.label for r in rows])
    ax_c.invert_yaxis()
    ax_c.set_xlabel("audit readout")
    ax_c.set_xticks([0, 0.5, 1.0], ["0", "0.5", "1"])
    ax_c.grid(axis="x", color=COLORS["grid"], lw=0.6)
    for i, row in enumerate(rows):
        count_val = max(0.0, min(1.0, row.r_count))
        tius_val = max(0.0, min(1.0, row.tius_shuffle))
        ax_c.plot([count_val, tius_val], [i, i], color="#C9D0D6", lw=2.0, zorder=1)
        ax_c.scatter(count_val, i, s=42, marker="o", color=COLORS["count"], edgecolor="white", linewidth=0.8, zorder=3)
        ax_c.scatter(tius_val, i, s=45, marker="s", color=COLORS["temporal"], edgecolor="white", linewidth=0.8, zorder=3)
    handles_c = [
        mpl.lines.Line2D([], [], marker="o", color=COLORS["count"], linestyle="", label="count sufficiency"),
        mpl.lines.Line2D([], [], marker="s", color=COLORS["temporal"], linestyle="", label="shuffle TIUS"),
    ]
    ax_c.legend(handles=handles_c, frameon=False, loc="lower center", bbox_to_anchor=(0.52, 1.04), ncol=2, handletextpad=0.35, columnspacing=0.9)

    save(fig, "fig04_count_ceiling_regime_map")


def read_ladder() -> pd.DataFrame:
    df = pd.read_csv(ROOT / "paper/tables/temporal_resolution_ladder_table.csv")
    for col in ["R_block", "Test acc", "Balanced acc"]:
        parsed = df[col].apply(parse_pm)
        df[col + "_mean"] = [x[0] for x in parsed]
        df[col + "_sd"] = [x[1] for x in parsed]
    return df


def fig05_temporal_resolution() -> None:
    df = read_ladder()
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.25), gridspec_kw={"width_ratios": [1.0, 1.25], "wspace": 0.34})
    ax_a, ax_b = axes
    colors = {"Temporal-SHD": COLORS["temporal_shd"], "SSC": COLORS["ssc"]}
    markers = {"Temporal-SHD": "o", "SSC": "s"}

    panel(ax_a, "A")
    for dataset, sub in df.groupby("Dataset", sort=False):
        sub = sub.sort_values("Blocks")
        r_raw = sub["R_block_mean"].to_numpy()
        r_sd = sub["R_block_sd"].to_numpy()
        r_plot = np.minimum(r_raw, 1.0)
        r_low = r_raw - r_sd
        r_high = r_raw + r_sd
        yerr_low = r_plot - np.maximum(r_low, 0.0)
        yerr_high = np.minimum(r_high, 1.0) - r_plot
        yerr = np.vstack([np.maximum(yerr_low, 0.0), np.maximum(yerr_high, 0.0)])
        ax_a.errorbar(
            sub["Blocks"],
            r_plot,
            yerr=yerr,
            marker=markers[dataset],
            lw=1.8,
            ms=5,
            capsize=2.5,
            color=colors[dataset],
            label=dataset,
        )
        for b, raw in zip(sub["Blocks"], r_raw):
            if raw > 1.0:
                ax_a.text(
                    b,
                    1.035,
                    ">1",
                    ha="center",
                    va="bottom",
                    fontsize=7.0,
                    color=colors[dataset],
                )
    ax_a.axhline(0.5, color="#B7BDC4", lw=0.9, ls="--")
    ax_a.axhline(1.0, color="#B7BDC4", lw=0.9, ls=":")
    ax_a.set_xscale("log", base=2)
    ax_a.set_xticks([2, 4, 8, 16], ["2", "4", "8", "16"])
    ax_a.set_ylim(0, 1.10)
    ax_a.set_xlabel("temporal blocks")
    ax_a.set_ylabel("recovered temporal utility, R_block")
    ax_a.legend(frameon=False, loc="lower right")
    ax_a.grid(axis="y", color=COLORS["grid"], lw=0.6)
    ax_a.text(2.05, 1.02, "temporal reference", fontsize=7, color=COLORS["chance"])

    panel(ax_b, "B")
    x_labels = ["count", "B=2", "B=4", "B=8", "B=16", "temporal"]
    x = np.arange(len(x_labels))
    offsets = {"Temporal-SHD": -0.07, "SSC": 0.07}
    for dataset, sub in df.groupby("Dataset", sort=False):
        sub = sub.sort_values("Blocks")
        chance = float(sub["Chance"].iloc[0])
        temporal = float(sub["Temporal clean"].iloc[0])
        # Count-only empirical ceiling comes from NC-E1.
        count_rows = {r.label: r for r in load_regime_rows()}
        count_val = count_rows[dataset].count
        yvals = [count_val] + sub["Test acc_mean"].tolist() + [temporal]
        yerrs = [count_rows[dataset].count_sd] + sub["Test acc_sd"].tolist() + [0.0]
        ax_b.errorbar(
            x + offsets[dataset],
            yvals,
            yerr=yerrs,
            marker=markers[dataset],
            lw=1.5,
            ms=4.6,
            capsize=2,
            color=colors[dataset],
            label=dataset,
        )
        ax_b.axhline(chance, color=colors[dataset], lw=0.7, ls="--", alpha=0.45)
    ax_b.set_xticks(x, x_labels)
    ax_b.set_xlim(-0.35, len(x_labels) - 0.55)
    ax_b.set_ylabel("test accuracy")
    ax_b.grid(axis="y", color=COLORS["grid"], lw=0.6)
    ax_b.legend(frameon=False, loc="upper left")
    save(fig, "fig05_temporal_resolution_ladder")


def load_jitter_curve(path: str, dataset: str, method: str | None = None) -> pd.DataFrame:
    df = pd.read_csv(ROOT / path)
    if method is not None and "method" in df.columns:
        df = df[df["method"] == method].copy()
    if "condition" in df.columns:
        df = df[df["condition"] == "circular_jitter"].copy()
    return df.assign(dataset=dataset)


def fig06_jitter_uncertainty() -> None:
    curves = [
        load_jitter_curve("results/autodl_v100/shd_classic/shd_classic_reclif_jitter_aggregate.csv", "Classic SHD"),
        load_jitter_curve("results/autodl_v100/temporal_shd/bestval_jitter_sweep/temporal_shd_bestval_jitter_sweep_aggregate.csv", "Temporal-SHD"),
        load_jitter_curve("results/autodl_5090/evidence_sprint_20260519_summaries/ssc_norm_jitter_aggregate.csv", "SSC", "RecurrentLIFSNN"),
    ]
    chance = {"Classic SHD": 0.05, "Temporal-SHD": 0.05, "SSC": 1.0 / 35.0}
    colors = {"Classic SHD": COLORS["classic"], "Temporal-SHD": COLORS["temporal_shd"], "SSC": COLORS["ssc"]}
    markers = {"Classic SHD": "o", "Temporal-SHD": "s", "SSC": "^"}
    ci = pd.read_csv(ROOT / "results/analysis/counterfactual_uncertainty_20260521/counterfactual_uncertainty_summary.csv")
    ci = ci[ci["group_id"].isin(["classic_shd_reclif", "temporal_shd_reclif", "ssc_reclif"])].copy()
    name_map = {
        "classic_shd_reclif": "Classic SHD",
        "temporal_shd_reclif": "Temporal-SHD",
        "ssc_reclif": "SSC",
    }
    ci["dataset"] = ci["group_id"].map(name_map)

    fig = plt.figure(figsize=(7.4, 5.0))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1.0], width_ratios=[1.35, 1.0], hspace=0.42, wspace=0.34)
    ax_a = fig.add_subplot(gs[0, :])
    ax_b = fig.add_subplot(gs[1, 0])
    ax_c = fig.add_subplot(gs[1, 1])

    panel(ax_a, "A", x=-0.045, y=1.08)
    for sub in curves:
        ds = sub["dataset"].iloc[0]
        sub = sub.sort_values("jitter_bins")
        clean = float(sub[sub["jitter_bins"] == 0]["accuracy_mean"].iloc[0])
        denom = clean - chance[ds]
        rho = (sub["accuracy_mean"] - chance[ds]) / denom
        rho_sd = sub["accuracy_std"] / denom
        xpos = np.arange(len(sub))
        ax_a.plot(xpos, rho, marker=markers[ds], color=colors[ds], lw=1.8, ms=4.6, label=ds)
        ax_a.fill_between(xpos, rho - rho_sd, rho + rho_sd, color=colors[ds], alpha=0.13, lw=0)
        label_y = float(rho.iloc[-1])
        if ds == "Temporal-SHD":
            label_y += 0.035
        elif ds == "SSC":
            label_y -= 0.035
        ax_a.text(xpos[-1] + 0.13, label_y, ds, color=colors[ds], fontsize=7.2, va="center")
    ax_a.axhline(0.5, color="#B7BDC4", lw=0.9, ls="--")
    ax_a.set_xticks(np.arange(7), ["0", "1", "2", "4", "8", "16", "32"])
    ax_a.set_xlim(-0.2, 6.75)
    ax_a.set_ylim(-0.03, 1.08)
    ax_a.set_ylabel("normalized clean-over-chance margin")
    ax_a.set_xlabel("circular jitter radius (bins)")
    ax_a.grid(axis="y", color=COLORS["grid"], lw=0.6)

    panel(ax_b, "B", x=-0.13, y=1.1)
    ci = ci.set_index("dataset").loc[["Temporal-SHD", "SSC", "Classic SHD"]].reset_index()
    ypos = np.arange(len(ci))
    for i, row in ci.iterrows():
        x = row["j50_mean"]
        lo = row["j50_ci_low"]
        hi = row["j50_ci_high"]
        ax_b.errorbar(x, i, xerr=[[x - lo], [hi - x]], fmt="o", color=colors[row["dataset"]], capsize=3, ms=5.2)
        ax_b.text(hi + 0.8, i, f"{x:.1f}", va="center", fontsize=7.4, color=COLORS["text"])
    ax_b.set_yticks(ypos, ci["dataset"])
    ax_b.invert_yaxis()
    ax_b.set_xlim(0, 31)
    ax_b.set_xlabel("J50 with bootstrap interval (bins)")
    ax_b.grid(axis="x", color=COLORS["grid"], lw=0.6)

    panel(ax_c, "C", x=-0.18, y=1.1)
    ci2 = ci.set_index("dataset").loc[["Classic SHD", "Temporal-SHD", "SSC"]].reset_index()
    x = np.arange(len(ci2))
    vals = ci2["tius_shuffle_mean"].values
    lows = vals - ci2["tius_shuffle_ci_low"].values
    highs = ci2["tius_shuffle_ci_high"].values - vals
    ax_c.bar(x, vals, color=[colors[d] for d in ci2["dataset"]], width=0.55, alpha=0.9)
    ax_c.errorbar(x, vals, yerr=[lows, highs], fmt="none", ecolor=COLORS["text"], lw=0.9, capsize=2.5)
    ax_c.axhline(1.0, color="#B7BDC4", lw=0.8, ls=":")
    ax_c.set_xticks(x, ["Classic\nSHD", "Temporal-\nSHD", "SSC"])
    ax_c.set_ylim(0, 1.08)
    ax_c.set_ylabel("shuffle TIUS")
    ax_c.grid(axis="y", color=COLORS["grid"], lw=0.6)
    save(fig, "fig06_jitter_uncertainty")


def fig07_model_triangulation() -> None:
    """Show that timing-dominant speech survives model-role triangulation."""

    temporal_gru = pd.read_csv(ROOT / "results/autodl_v100/temporal_shd/gru/temporal_shd_gru_jitter_aggregate.csv")
    temporal_gru_clean = temporal_gru[temporal_gru["condition"] == "clean"].iloc[0]
    temporal_gru_shuffle = temporal_gru[temporal_gru["condition"] == "shuffle"].iloc[0]
    ci = pd.read_csv(ROOT / "results/analysis/counterfactual_uncertainty_20260521/counterfactual_uncertainty_summary.csv")
    ci = ci.set_index("group_id")
    ssc_topup = pd.read_csv(ROOT / "results/autodl_5090_2/ssc_seed_balance_20260521/ssc_seed_balance_summary.csv")

    datasets = {
        "Temporal-SHD": {
            "chance": 0.05,
            "rows": [
                ("Count ceiling", 0.0510, 0.0021, 0.0510, 0.0021, COLORS["count"]),
                (
                    "RecurrentLIFSNN",
                    float(ci.loc["temporal_shd_reclif", "clean_mean"]),
                    (float(ci.loc["temporal_shd_reclif", "clean_ci_high"]) - float(ci.loc["temporal_shd_reclif", "clean_ci_low"])) / 3.92,
                    float(ci.loc["temporal_shd_reclif", "shuffle_mean"]),
                    (float(ci.loc["temporal_shd_reclif", "shuffle_ci_high"]) - float(ci.loc["temporal_shd_reclif", "shuffle_ci_low"])) / 3.92,
                    COLORS["temporal"],
                ),
                (
                    "TemporalGRU",
                    float(temporal_gru_clean["accuracy_mean"]),
                    float(temporal_gru_clean["accuracy_std"]),
                    float(temporal_gru_shuffle["accuracy_mean"]),
                    float(temporal_gru_shuffle["accuracy_std"]),
                    "#555C66",
                ),
            ],
        },
        "SSC": {
            "chance": 1.0 / 35.0,
            "rows": [
                ("Count ceiling", 0.0274, 0.0015, 0.0274, 0.0015, COLORS["count"]),
                (
                    "RecurrentLIFSNN",
                    float(ci.loc["ssc_reclif", "clean_mean"]),
                    (float(ci.loc["ssc_reclif", "clean_ci_high"]) - float(ci.loc["ssc_reclif", "clean_ci_low"])) / 3.92,
                    float(ci.loc["ssc_reclif", "shuffle_mean"]),
                    (float(ci.loc["ssc_reclif", "shuffle_ci_high"]) - float(ci.loc["ssc_reclif", "shuffle_ci_low"])) / 3.92,
                    COLORS["temporal"],
                ),
                (
                    "TemporalGRU",
                    float(ci.loc["ssc_gru", "clean_mean"]),
                    (float(ci.loc["ssc_gru", "clean_ci_high"]) - float(ci.loc["ssc_gru", "clean_ci_low"])) / 3.92,
                    float(ci.loc["ssc_gru", "shuffle_mean"]),
                    (float(ci.loc["ssc_gru", "shuffle_ci_high"]) - float(ci.loc["ssc_gru", "shuffle_ci_low"])) / 3.92,
                    "#555C66",
                ),
            ],
        },
    }

    fig = plt.figure(figsize=(7.4, 4.3))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 0.85], hspace=0.48, wspace=0.34)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[1, :])

    def dumbbell(ax: mpl.axes.Axes, title: str, spec: dict[str, object]) -> None:
        roles = [r[0] for r in spec["rows"]]  # type: ignore[index]
        role_labels = {
            "Count ceiling": "Count ceiling",
            "RecurrentLIFSNN": "R-LIF SNN",
            "TemporalGRU": "TemporalGRU",
        }
        y = np.arange(len(roles))
        ax.axvline(float(spec["chance"]), color=COLORS["chance"], lw=0.9, ls="--")
        for i, (role, clean, clean_sd, shuffle, shuffle_sd, color) in enumerate(spec["rows"]):  # type: ignore[index]
            ax.plot([shuffle, clean], [i, i], color="#C9D0D6", lw=2.0, zorder=1)
            ax.errorbar(shuffle, i, xerr=shuffle_sd, fmt="o", color=COLORS["shuffle"], ms=4.5, capsize=2, zorder=3)
            marker = "D" if role == "Count ceiling" else "o"
            ax.errorbar(clean, i, xerr=clean_sd, fmt=marker, color=color, ms=4.8, capsize=2, zorder=4)
        ax.set_yticks(y, [role_labels.get(role, role) for role in roles])
        ax.tick_params(axis="y", labelrotation=45, labelsize=7.6)
        for label in ax.get_yticklabels():
            label.set_horizontalalignment("right")
            label.set_verticalalignment("center")
            label.set_rotation_mode("anchor")
        ax.invert_yaxis()
        ax.set_xlim(0, 0.62)
        ax.set_xlabel("test accuracy")
        ax.grid(axis="x", color=COLORS["grid"], lw=0.6)

    panel(ax_a, "A")
    dumbbell(ax_a, "Temporal-SHD", datasets["Temporal-SHD"])
    panel(ax_b, "B")
    dumbbell(ax_b, "SSC", datasets["SSC"])
    ax_b.set_xlim(0, 0.48)

    handles = [
        mpl.lines.Line2D([], [], marker="D", color=COLORS["count"], linestyle="", label="count ceiling"),
        mpl.lines.Line2D([], [], marker="o", color=COLORS["temporal"], linestyle="", label="temporal clean"),
        mpl.lines.Line2D([], [], marker="o", color=COLORS["shuffle"], linestyle="", label="shuffle"),
    ]
    ax_b.legend(handles=handles, frameon=False, loc="upper right")

    panel(ax_c, "C", x=-0.055, y=1.12)
    stability_rows = [
        ("R-LIF\ninitial", float(ci.loc["ssc_reclif", "tius_shuffle_mean"]), float(ci.loc["ssc_reclif", "tius_shuffle_ci_low"]), float(ci.loc["ssc_reclif", "tius_shuffle_ci_high"]), COLORS["temporal"]),
        (
            "R-LIF\ntop-up",
            float(ssc_topup[ssc_topup["model"] == "recurrent_lif_snn"]["tius_shuffle_mean"].iloc[0]),
            np.nan,
            np.nan,
            COLORS["temporal"],
        ),
        ("GRU\ninitial", float(ci.loc["ssc_gru", "tius_shuffle_mean"]), float(ci.loc["ssc_gru", "tius_shuffle_ci_low"]), float(ci.loc["ssc_gru", "tius_shuffle_ci_high"]), "#555C66"),
        (
            "GRU\ntop-up",
            float(ssc_topup[ssc_topup["model"] == "temporal_gru"]["tius_shuffle_mean"].iloc[0]),
            np.nan,
            np.nan,
            "#555C66",
        ),
    ]
    xs = np.arange(len(stability_rows))
    vals = np.array([r[1] for r in stability_rows])
    ax_c.axhspan(0.95, 1.02, color="#EEF4F1", zorder=0)
    for i, (name, val, lo, hi, color) in enumerate(stability_rows):
        if math.isfinite(lo) and math.isfinite(hi):
            ax_c.errorbar(i, val, yerr=[[val - lo], [hi - val]], fmt="o", color=color, ms=5, capsize=2.5)
        else:
            ax_c.scatter(i, val, color=color, s=40, marker="s")
        ax_c.text(i, val + 0.012, f"{val:.2f}", ha="center", va="bottom", fontsize=7.0, color=color)
    ax_c.set_xticks(xs, [r[0] for r in stability_rows])
    ax_c.set_ylim(0.94, 1.03)
    ax_c.set_ylabel("SSC shuffle TIUS")
    ax_c.grid(axis="y", color=COLORS["grid"], lw=0.6)
    save(fig, "fig07_model_triangulation")


def fig08_boundaries_and_claim_sieve() -> None:
    ctc = pd.read_csv(ROOT / "paper/tables/ctc_claim_sieve_table.csv")
    nmnist = pd.read_csv(ROOT / "paper/tables/nmnist_timing_screen_table.csv")
    nmnist = nmnist.set_index("Model")

    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.2), gridspec_kw={"width_ratios": [1.05, 1.0], "wspace": 0.40})
    ax_a, ax_b = axes

    panel(ax_a, "A")
    y = np.arange(len(ctc))[::-1]
    vals = ctc["delta_auc"].values
    stage_map = {
        "Pilot signal": "3-seed\nscreen",
        "Seed extension": "same-protocol\ncheck",
        "Independent dataset": "independent\ncheck",
        "Component lead": "component\nablation",
    }
    ctc_labels = []
    component_idx = 0
    for stage in ctc["stage"]:
        label = stage_map.get(stage, stage)
        if stage == "Component lead":
            component_idx += 1
            label = f"component\nablation {component_idx}"
        ctc_labels.append(label)
    colors = [COLORS["temporal"] if v > 0 else COLORS["shuffle"] for v in vals]
    ax_a.axvline(0, color=COLORS["chance"], lw=0.9)
    ax_a.barh(y, vals, color=colors, height=0.58, alpha=0.90)
    ax_a.set_yticks(y, ctc_labels)
    ax_a.set_xlabel("delta jitter AUC")
    ax_a.grid(axis="x", color=COLORS["grid"], lw=0.6)
    xmax = max(abs(vals.min()), abs(vals.max())) * 1.35
    ax_a.set_xlim(-xmax, xmax)
    for yi, v, comp in zip(y, vals, ctc["comparison"]):
        ha = "left" if v >= 0 else "right"
        dx = 0.00055 if v >= 0 else -0.00055
        ax_a.text(v + dx, yi, f"{v:+.4f}", va="center", ha=ha, fontsize=6.9, color=COLORS["text"])
        ax_a.text(-xmax * 0.96, yi - 0.31, comp, va="top", ha="left", fontsize=5.7, color="#626B73")

    panel(ax_b, "B")
    # Event-vision screen values use the corresponding temporal model as the
    # denominator; high x/y means timing destruction is not a clean diagnostic win.
    event_points = []
    count_clean, _ = parse_pm(nmnist.loc["count_mlp", "Clean"])
    for model, label, color in [
        ("recurrent_lif_snn", "N-MNIST R-LIF", COLORS["temporal"]),
        ("temporal_gru", "N-MNIST GRU", "#555C66"),
    ]:
        clean, _ = parse_pm(nmnist.loc[model, "Clean"])
        shuffle, _ = parse_pm(nmnist.loc[model, "Shuffle"])
        chance = 0.10
        event_points.append((label, (count_clean - chance) / (clean - chance), (shuffle - chance) / (clean - chance), color))
    dvs_count = 0.6790
    dvs_clean = 0.6932
    dvs_shuffle = 0.6679
    event_points.append(("DVS-Gesture", (dvs_count - 0.5) / (dvs_clean - 0.5), (dvs_shuffle - 0.5) / (dvs_clean - 0.5), COLORS["dvs"]))
    ax_b.add_patch(patches.Rectangle((0.45, 0.45), 0.65, 0.65, color="#F6E9E4", zorder=0))
    ax_b.axvline(0.1, color="#B8C0C8", ls="--", lw=0.9)
    ax_b.axhline(0.15, color="#B8C0C8", ls="--", lw=0.9)
    offsets = {
        "N-MNIST R-LIF": (-0.06, -0.065, "right"),
        "N-MNIST GRU": (-0.06, 0.045, "right"),
        "DVS-Gesture": (-0.06, -0.065, "right"),
    }
    for label, xval, yval, color in event_points:
        ax_b.scatter(xval, yval, s=62, color=color, edgecolor="white", linewidth=0.8, zorder=3)
        dx, dy, ha = offsets[label]
        ax_b.text(xval + dx, yval + dy, label, fontsize=7.0, color=COLORS["text"], ha=ha)
    ax_b.set_xlim(0, 1.08)
    ax_b.set_ylim(0, 1.08)
    ax_b.set_xlabel("count sufficiency ratio")
    ax_b.set_ylabel("shuffle retention ratio")
    ax_b.grid(color=COLORS["grid"], lw=0.5, alpha=0.7)
    ax_b.text(0.50, 0.50, "boundary\nzone", fontsize=7, color="#7C4D3B")
    save(fig, "fig08_boundaries_and_claim_sieve")


def main() -> int:
    setup_style()
    fig04_regime_map()
    fig05_temporal_resolution()
    fig06_jitter_uncertainty()
    fig07_model_triangulation()
    fig08_boundaries_and_claim_sieve()
    print(f"Wrote asset-freeze figures to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
