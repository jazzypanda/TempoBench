# SSC Timing-Audit Table

Source artifacts:

- `results/autodl_5090/evidence_sprint_20260519/ssc_norm_audit/*.json`
- `results/autodl_5090/evidence_sprint_20260519_summaries/ssc_norm_audit_summary.csv`

All rows use `ssc_norm.h5`, 20 epochs, three seeds, and full circular-jitter evaluation over `{0,1,2,4,8,16,32}`.

| Model | n | Clean accuracy | Shuffle accuracy | TIUS shuffle | Accuracy AUC | Mean nonzero TIUS | Interpretation |
|---|---:|---:|---:|---:|---:|---:|---|
| CountMLP h512 | 3 | 0.0270 +/- 0.0014 | 0.0270 +/- 0.0014 | 0.0000 | 0.0270 | 0.0000 | Near 35-way chance; no count shortcut. |
| RecurrentLIFSNN h256 | 3 | 0.2459 +/- 0.0168 | 0.0303 +/- 0.0023 | 0.9918 | 0.0766 | 0.5242 | Learns timing, then collapses under timing destruction. |
| TemporalGRU h256 | 3 | 0.4302 +/- 0.0057 | 0.0295 +/- 0.0029 | 0.9977 | 0.0925 | 0.6467 | Dense temporal reference confirms learnable timing structure. |

Paper-facing readout:

- SSC is now the strongest independent replication that the audit can identify a timing-dominant speech regime beyond Temporal-SHD.
- The low CountMLP result is especially valuable because it makes the timing claim cleaner than classic SHD.
- The TemporalGRU result should be explained as a reference for temporal information, not as a negative result against SNNs.
