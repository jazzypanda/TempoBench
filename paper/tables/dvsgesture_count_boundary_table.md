# DVS-Gesture Count-Cache Boundary Table

Source artifacts:

- `results/autodl_5090/evidence_sprint_20260519/dvsgesture_count_boundary/*.json`
- `results/autodl_5090/evidence_sprint_20260519_summaries/dvsgesture_count_boundary_summary.csv`

All rows use the DVS-Gesture t20/s4 count-valued dense cache, 30 epochs, three seeds, and circular jitter bins `{0,1,2,4,8}`.

| Model | n | Clean accuracy | Shuffle accuracy | TIUS shuffle | Accuracy AUC | Mean nonzero TIUS | Interpretation |
|---|---:|---:|---:|---:|---:|---:|---|
| CountMLP h512 | 3 | 0.6932 +/- 0.0100 | 0.6932 +/- 0.0100 | 0.0000 | 0.6932 | 0.0000 | Strong count/appearance shortcut. |
| RecurrentLIFSNN h512 | 3 | 0.6629 +/- 0.0361 | 0.6742 +/- 0.0379 | -0.0198 | 0.6740 | -0.0172 | No useful timing sensitivity under this cache. |
| TemporalGRU h256 | 3 | 0.8548 +/- 0.0022 | 0.8131 +/- 0.0133 | 0.0546 | 0.6972 | 0.2144 | Timing helps somewhat, but high shuffle accuracy remains. |

Paper-facing readout:

- DVS-Gesture is a boundary case, not a timing-dominant benchmark for this paper.
- The count-cache result is stronger than the binary-cache result for showing that event-vision accuracy can survive timing destruction.
- Do not run event CTC on this cache unless the manuscript explicitly needs a negative appendix.
