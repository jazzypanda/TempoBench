# TempoBench

Code and numerical artifacts for the manuscript:

**Auditing Count Shortcuts and Temporal-Resolution Claims in Spiking Neural Networks**

TempoBench is a small audit framework for testing whether spike/event benchmark
performance depends on temporal structure beyond feature-wise event counts. The
repository contains the reusable Python package, cache-building utilities,
experiment entry points, frozen manuscript tables, and compact result artifacts
used by the paper.

## What Is Included

- `src/tempobench/`: reusable data utilities, count-preserving transforms,
  metrics, baseline models, and training helpers.
- `scripts/`: command-line entry points for cache construction, benchmark
  audits, temporal-resolution ladders, CTC-style stress tests, summaries, and
  manuscript figures.
- `protocols/`: the TempoBench audit protocol.
- `paper/tables/`: frozen CSV/Markdown tables used by the manuscript.
- `results/`: compact per-run JSON/CSV/Markdown artifacts; raw datasets and
  trained checkpoints are not included.
- `data_manifests/`: dataset and cache manifests from the manuscript runs.
- `figures/asset_freeze/`: publication figure outputs generated from the frozen
  assets.

## Installation

The code was developed with Python 3.10+ and PyTorch. For editable use:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -e ".[dev]"
```

Some dataset builders depend on `tonic`, and the spiking baselines use
`snntorch`. GPU training scripts automatically use CUDA when available.

## Typical Entry Points

Download Temporal-SHD/SSC files:

```bash
python scripts/download_temporal_speech.py --root datasets/raw/temporal-shd
```

Build dense SHD cache:

```bash
python scripts/build_shd_classic_cache.py \
  --root datasets/raw/shd \
  --output datasets/processed/shd_classic/shd_classic_t100.npz
```

Run a small Temporal-SHD audit:

```bash
python scripts/run_temporal_speech_mvp.py \
  --data-path datasets/raw/temporal-shd/shd_norm.mat \
  --model recurrent_lif_snn \
  --hidden-dim 256 \
  --epochs 20 \
  --output results/local/temporal_shd_reclif_seed0.json
```

Run the count-ceiling audit used as the main count-only control:

```bash
python scripts/run_neuro_count_ceiling_audit.py \
  --run-root runs/neuro_count_ceiling
```

Generate the frozen manuscript figures from included summary artifacts:

```bash
python scripts/make_asset_freeze_figures.py
```

## Data

Raw datasets are not redistributed here. The scripts either download public
datasets through their original sources or expect local paths under
`datasets/`. See `docs/REPRODUCIBILITY.md` and `data_manifests/` for the cache
formats used in the manuscript.

## Scope

This repository is a research artifact for the paper. It is not a leaderboard
package and does not claim hardware energy efficiency. Spike rate and related
quantities are reported only as audit diagnostics unless a separate hardware
protocol is supplied.

