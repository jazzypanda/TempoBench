# CTC Ablation Stress-Test Table

Source artifacts:

- `results/autodl_5090/evidence_sprint_20260519_summaries/temporal_shd_h512_8seed_ctc_ablation_fulljitter.md`
- `results/autodl_5090/evidence_sprint_20260519_summaries/ssc_norm_ctc_ablation_method_fulljitter.md`
- `figures/temporal_shd_h512_8seed_ctc_ablation_fulljitter_5090.svg`
- `figures/ssc_norm_ctc_ablation_method_fulljitter_5090.svg`

## Temporal-SHD h512, eight seeds

All rows use RecurrentLIFSNN h512, 30 epochs, validation-best checkpoint selection, and circular jitter bins `{0,1,2,4,8,16,32}`.

| Method | n | Clean accuracy | Accuracy AUC | Mean nonzero TIUS | Interpretation |
|---|---:|---:|---:|---:|---|
| CE | 8 | 0.4910 +/- 0.0295 | 0.1667 | 0.4807 | Baseline. |
| jitter_aug | 8 | 0.4837 +/- 0.0320 | 0.1652 | 0.4713 | Ordinary jitter training is competitive on TIUS. |
| CTC-tiny | 8 | 0.4908 +/- 0.0183 | 0.1663 | 0.4725 | Original combined CTC objective does not beat CE on AUC. |
| CTC-no-KL | 8 | 0.4982 +/- 0.0172 | 0.1708 | 0.4769 | Counter-entropy-only variant improves AUC over CE. |
| CTC-no-counter | 8 | 0.4951 +/- 0.0164 | 0.1755 | 0.4577 | Consistency-only variant is best on both AUC and mean TIUS. |

## SSC h256, three seeds

All rows use RecurrentLIFSNN h256, 20 epochs, validation-best checkpoint selection, and circular jitter bins `{0,1,2,4,8,16,32}`.

| Method | n | Clean accuracy | Accuracy AUC | Mean nonzero TIUS | Interpretation |
|---|---:|---:|---:|---:|---|
| CE+spike | 3 | 0.2528 +/- 0.0176 | 0.0754 | 0.5427 | Strong supervised baseline. |
| jitter_aug | 3 | 0.2534 +/- 0.0093 | 0.0770 | 0.5228 | Competitive ordinary augmentation. |
| CTC-tiny | 3 | 0.2336 +/- 0.0037 | 0.0728 | 0.5121 | Original combined CTC objective hurts clean/AUC. |
| CTC-no-KL | 3 | 0.2578 +/- 0.0164 | 0.0787 | 0.5208 | Best clean/AUC in SSC. |
| CTC-no-counter | 3 | 0.2495 +/- 0.0120 | 0.0763 | 0.5193 | Similar TIUS to no-KL but lower clean/AUC. |

Paper-facing readout:

- The original CTC-tiny combination is not the right method claim.
- Simplified one-term variants are more informative: consistency-only is strongest on Temporal-SHD, while counter-entropy-only is strongest on SSC.
- This is a promising mechanism lead, but not yet a mature general method. Phrase it as "the audit reveals which objective components help in timing-dominant regimes" rather than "CTC-tiny is a universal improvement."
