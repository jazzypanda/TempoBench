# Temporal-SHD h512 Eight-Seed Method Robustness Table

Source artifacts:

- `results/autodl_5090/temporal_shd/h512_blockA_30ep/*.json`
- `results/autodl_5090/evidence_sprint_20260519/temporal_shd_seed_extension/*.json`
- `results/autodl_5090/evidence_sprint_20260519_summaries/temporal_shd_h512_8seed_fulljitter.md`

All rows use RecurrentLIFSNN h512, 30 epochs, validation-best checkpoint selection, and circular jitter bins `{0,1,2,4,8,16,32}` on Temporal-SHD.

| Method | n | Clean accuracy | Accuracy AUC | Mean nonzero TIUS | Interpretation |
|---|---:|---:|---:|---:|---|
| CE | 8 | 0.4910 +/- 0.0295 | 0.1667 | 0.4807 | Best AUC in the stricter seed extension. |
| CE+spike | 8 | 0.4911 +/- 0.0212 | 0.1588 | 0.5098 | Spike penalty does not improve robustness. |
| CTC-tiny | 8 | 0.4908 +/- 0.0183 | 0.1663 | 0.4725 | No robust AUC win; near-best TIUS. |
| jitter_aug | 8 | 0.4837 +/- 0.0320 | 0.1652 | 0.4713 | Comparable to CTC-tiny on TIUS. |

Paper-facing readout:

- Use this table to replace the three-seed table as the stricter method summary.
- Do not claim CTC-tiny is a robust method improvement.
- If CTC-tiny remains in the manuscript, frame it as a small stress-test objective whose initial signal is partly explained by seed variance and ordinary jitter training.
