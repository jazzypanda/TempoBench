# Reproducibility Notes

This repository is the public-facing code and artifact subset for the
TempoBench manuscript. It contains scripts, frozen numeric tables, compact
result summaries, and dataset/cache manifests. It does not contain raw datasets
or trained checkpoints.

## Directory Roles

- `src/tempobench/`: importable Python package.
- `scripts/`: experiment, summary, cache, and figure-generation entry points.
- `protocols/tempo_bench_protocol.md`: audit protocol definition.
- `paper/tables/`: source tables used by the manuscript.
- `results/`: compact run summaries and per-seed JSON/CSV artifacts.
- `data_manifests/`: hashes, sizes, and cache metadata where available.
- `figures/asset_freeze/`: generated PDF/PNG/SVG figures for the frozen asset
  package.

## Dataset Roots

Scripts use local paths under `datasets/` by default where practical:

- `datasets/raw/temporal-shd/shd_norm.mat`
- `datasets/raw/temporal-shd/ssc_norm.h5`
- `datasets/raw/shd/`
- `datasets/processed/shd_classic/shd_classic_t100.npz`
- `datasets/processed/dvsgesture/dvsgesture_t20_s4_full_binary.npz`
- `datasets/processed/nmnist/nmnist_t20_s2_2k_1k.npz`

The manuscript run manifests retain the absolute paths used on the compute
machine. Treat those paths as provenance records, not required local locations.

## Main Reproduction Layers

1. **Dataset/cache construction**
   - `scripts/download_temporal_speech.py`
   - `scripts/build_shd_classic_cache.py`
   - `scripts/build_event_dense_cache.py`

2. **Model and audit runs**
   - `scripts/run_temporal_speech_mvp.py`
   - `scripts/run_shd_classic_suite.py`
   - `scripts/run_temporal_speech_ctc.py`
   - `scripts/run_neuro_count_ceiling_audit.py`
   - `scripts/run_neuro_temporal_resolution_ladder.py`

3. **Summary and figure assets**
   - `scripts/collect_neuro_gate_results.py`
   - `scripts/make_counterfactual_uncertainty_summary.py`
   - `scripts/make_asset_freeze_figures.py`

## Notes

- Count-preserving shuffle, reversal, and circular jitter are diagnostic probes
  for trained-model temporal dependence; they are not direct estimators of the
  population Bayes timing gap.
- Hardware-efficiency claims are outside the scope of this artifact. The code
  reports spike rate and simple proxies only as diagnostics.
- This cleanup did not rerun smoke tests; it only organized the artifact for
  release and manuscript availability.

