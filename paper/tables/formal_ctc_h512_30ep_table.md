# Formal Temporal-SHD h512 30ep CTC Table

Status: historical three-seed table. Use `paper/final_tables/table2_method_stress_summary.md`
and `paper/tables/temporal_shd_h512_8seed_method_table.md` for the current
paper-facing claim.

| Method | n | Clean | Accuracy AUC | Mean nonzero TIUS | ECE | Spike rate | Best epochs |
|---|---:|---:|---:|---:|---:|---:|---|
| CE | 3 | 0.4969 +/- 0.0307 | 0.1677 | 0.4861 | 0.0452 +/- 0.0030 | 0.1598 +/- 0.0826 | 26 20 15 |
| CE+spike | 3 | 0.5039 +/- 0.0043 | 0.1658 | 0.4969 | 0.0532 +/- 0.0225 | 0.2490 +/- 0.0292 | 25 26 27 |
| jitter_aug | 3 | 0.4969 +/- 0.0217 | 0.1656 | 0.4808 | 0.0612 +/- 0.0101 | 0.2334 +/- 0.0292 | 28 26 28 |
| CTC-tiny | 3 | 0.4998 +/- 0.0242 | 0.1701 | 0.4640 | 0.0575 +/- 0.0164 | 0.2141 +/- 0.0700 | 29 23 24 |

Historical readout: in this three-seed pilot, CTC-tiny preserved clean accuracy,
had the highest robustness AUC, and had the lowest mean nonzero TIUS. Current
readout after eight-seed extension and SSC checks: do not claim CTC-tiny is a
robust general method improvement.
