# Results Index

Last updated: 2026-05-20.

This file is an index of result artifacts only. It does not replace the append-only ledgers in `progress/logs/`; it points to the current evidence summaries so future work does not have to rediscover them from raw JSON folders.

## Current Entry Points

| Area | Artifact | Status |
|---|---|---|
| Current sprint summary | `results/autodl_5090/story_stress_sprint_20260520/summaries/story_stress_summary.md` | Current best entry point for 2026-05-20 story-stress results. |
| Story-stress scheduler summary | `results/autodl_5090/story_stress_sprint_20260520/logs/scheduler_summary.json` | 99/99 completed, 0 failed, 0 unlaunched. |
| Previous evidence sprint readout | `results/autodl_5090/evidence_sprint_20260519_summaries/evidence_sprint_readout.md` | Historical but still useful for eight-seed CTC-tiny downgrade, SSC audit, and DVS count boundary. |
| 5090 formal-stage readout | `results/autodl_5090/formal_stage_readout.md` | Historical snapshot before the evidence and story-stress sprints. |
| V100 Temporal-SHD timing curves | `results/autodl_v100/temporal_shd/bestval_jitter_sweep/temporal_shd_bestval_jitter_sweep_summary.md` | Main timing-resource curve source. |
| Classic SHD audit | `results/autodl_v100/shd_classic/shd_classic_summary.md` | Main classic-SHD shortcut source. |
| DVS-Gesture binary audit | `results/autodl_5090/dvsgesture/binary_t20_s4_baselines_30ep/dvsgesture_binary_baseline_summary.md` | T=20 binary event-vision boundary source. |

## Current Result Counts

These counts match `summaries/story_stress_long.csv` and `logs/scheduler_summary.json` for the 2026-05-20 story-stress sprint.

| Result block | JSON count | Notes |
|---|---:|---|
| `results/autodl_5090/story_stress_sprint_20260520/runs/temporal_shd_ctc_weight_sweep` | 33 | Temporal-SHD CTC component weight sweep. |
| `results/autodl_5090/story_stress_sprint_20260520/runs/ssc_ctc_weight_sweep` | 33 | SSC CTC component weight sweep. |
| `results/autodl_5090/story_stress_sprint_20260520/runs/ssc_capacity_40ep` | 15 | SSC h512/40ep capacity and method stress test. |
| `results/autodl_5090/story_stress_sprint_20260520/runs/dvsgesture_resolution_boundary` | 18 | DVS-Gesture T=10/T=40 count-cache boundary audit. |

## Interpretation Guardrails

- The current paper evidence is audit-first: rate/count shortcuts, timing-dominant regimes, timing degradation under jitter, and boundary conditions.
- CTC-family results are mechanism stress tests. The completed sweeps should not be rewritten as a universal method win.
- DVS-Gesture is a boundary/shortcut dataset under this protocol. T=40 TemporalGRU timing sensitivity is a nuance, not a reason to launch event CTC by default.
- No repair experiments are pending after the story-stress sprint.
