# 5090 Evidence Sprint Readout, 2026-05-19/20

Budget assigned: up to 10 RTX 5090 GPU-hours.

Actual scheduler wall time: about 3.20 single-5090 hours across four bounded scheduler launches.

All launched jobs completed successfully. No memory-pressure stop was reached, and the remote GPU was idle after sync.

## What Changed Scientifically

This sprint sharpened the paper in two ways:

1. It strengthened the core audit claim with an independent speech dataset.
2. It weakened the original method claim for CTC-tiny, while exposing a sharper mechanism lead: simplified CTC ablations outperform the combined objective.

That second result is useful. It prevents the paper from overfitting its narrative to a small three-seed advantage and pushes the manuscript toward the stronger claim: timing utility should be causally audited before SNN method claims are made. The ablation extension keeps a possible method story alive, but as an analyzed mechanism lead rather than a polished universal method.

## Main New Evidence

### 1. Temporal-SHD h512 eight-seed method check

Artifacts:

- `results/autodl_5090/evidence_sprint_20260519_summaries/temporal_shd_h512_8seed_fulljitter.md`
- `results/autodl_5090/evidence_sprint_20260519_summaries/temporal_shd_h512_8seed_fulljitter_aggregate.csv`
- `figures/temporal_shd_h512_8seed_method_fulljitter_5090.svg`

| Method | n | Clean | Accuracy AUC | Mean nonzero TIUS | Readout |
|---|---:|---:|---:|---:|---|
| CE | 8 | 0.4910 +/- 0.0295 | 0.1667 | 0.4807 | Best AUC after seed extension. |
| CE_spike | 8 | 0.4911 +/- 0.0212 | 0.1588 | 0.5098 | Spike penalty does not improve the robustness curve. |
| CTC_tiny | 8 | 0.4908 +/- 0.0183 | 0.1663 | 0.4725 | No robust AUC win; still near-best TIUS. |
| jitter_aug | 8 | 0.4837 +/- 0.0320 | 0.1652 | 0.4713 | Matches or slightly beats CTC_tiny on mean TIUS. |

Interpretation:

- The original three-seed CTC-tiny advantage was not stable enough to carry a main method claim.
- CTC-tiny remains an interesting stress-test objective, but not a robust method contribution.
- The paper should emphasize the audit protocol and use method experiments as a cautionary example.

### 2. CTC mechanism ablation on Temporal-SHD

Artifact:

- `results/autodl_5090/evidence_sprint_20260519_summaries/temporal_shd_ctc_ablation_summary.csv`

| Variant | n | Clean | Accuracy AUC | Mean nonzero TIUS | Readout |
|---|---:|---:|---:|---:|---|
| CTC_no_KL | 3 | 0.4921 +/- 0.0124 | 0.1688 | 0.4763 | Counter-entropy alone is not clearly beneficial. |
| CTC_no_counter | 3 | 0.4921 +/- 0.0275 | 0.1773 | 0.4555 | Removing the counterfactual entropy term improves this small ablation. |

Interpretation:

- The three-seed ablation hinted that the counter-entropy term in the original CTC-tiny recipe may hurt.
- This justified the extra seed extension below.

### 2b. CTC ablation extension on Temporal-SHD and SSC

Artifacts:

- `paper/tables/ctc_ablation_stress_test_table.md`
- `results/autodl_5090/evidence_sprint_20260519_summaries/temporal_shd_h512_8seed_ctc_ablation_fulljitter.md`
- `results/autodl_5090/evidence_sprint_20260519_summaries/ssc_norm_ctc_ablation_method_fulljitter.md`
- `figures/temporal_shd_h512_8seed_ctc_ablation_fulljitter_5090.svg`
- `figures/ssc_norm_ctc_ablation_method_fulljitter_5090.svg`

Temporal-SHD h512, eight seeds:

| Method | n | Clean | Accuracy AUC | Mean nonzero TIUS | Readout |
|---|---:|---:|---:|---:|---|
| CE | 8 | 0.4910 +/- 0.0295 | 0.1667 | 0.4807 | Baseline. |
| jitter_aug | 8 | 0.4837 +/- 0.0320 | 0.1652 | 0.4713 | Competitive on TIUS. |
| CTC_tiny | 8 | 0.4908 +/- 0.0183 | 0.1663 | 0.4725 | Original combined objective does not beat CE on AUC. |
| CTC_no_KL | 8 | 0.4982 +/- 0.0172 | 0.1708 | 0.4769 | Better AUC than CE/CTC_tiny. |
| CTC_no_counter | 8 | 0.4951 +/- 0.0164 | 0.1755 | 0.4577 | Best Temporal-SHD AUC and TIUS. |

SSC h256, three seeds:

| Method | n | Clean | Accuracy AUC | Mean nonzero TIUS | Readout |
|---|---:|---:|---:|---:|---|
| CE_spike | 3 | 0.2528 +/- 0.0176 | 0.0754 | 0.5427 | Strong supervised baseline. |
| jitter_aug | 3 | 0.2534 +/- 0.0093 | 0.0770 | 0.5228 | Competitive ordinary augmentation. |
| CTC_tiny | 3 | 0.2336 +/- 0.0037 | 0.0728 | 0.5121 | Combined objective hurts clean/AUC. |
| CTC_no_KL | 3 | 0.2578 +/- 0.0164 | 0.0787 | 0.5208 | Best SSC clean/AUC. |
| CTC_no_counter | 3 | 0.2495 +/- 0.0120 | 0.0763 | 0.5193 | Similar TIUS but weaker AUC. |

Interpretation:

- The original CTC-tiny combination is still downgraded.
- The new, sharper result is that one-term CTC variants are better diagnostics: consistency-only wins Temporal-SHD, counter-entropy-only wins SSC.
- This supports a mechanism-analysis story, not a mature general method claim.

### 3. SSC independent speech timing audit

Artifacts:

- `results/autodl_5090/evidence_sprint_20260519_summaries/ssc_norm_audit_summary.csv`
- `paper/tables/ssc_timing_audit_table.md`
- `figures/ssc_norm_timing_audit_bars_5090.svg`
- `figures/ssc_norm_jitter_sweep_5090.svg`
- `results/autodl_5090/evidence_sprint_20260519_summaries/ssc_norm_jitter_summary.md`

| Model | n | Clean | Shuffle | TIUS shuffle | Accuracy AUC | Readout |
|---|---:|---:|---:|---:|---:|---|
| CountMLP | 3 | 0.0270 +/- 0.0014 | 0.0270 +/- 0.0014 | 0.0000 | 0.0270 | Near 35-way chance and timing-invariant. |
| RecurrentLIFSNN | 3 | 0.2459 +/- 0.0168 | 0.0303 +/- 0.0023 | 0.9918 | 0.0766 | Learns above chance, then collapses under timing destruction. |
| TemporalGRU | 3 | 0.4302 +/- 0.0057 | 0.0295 +/- 0.0029 | 0.9977 | 0.0925 | Dense temporal reference confirms learnable timing structure. |

Interpretation:

- SSC gives the missing independent timing-dominant replication.
- This is now more valuable than expanding to larger backbones or H800 runs.
- The main paper should include SSC either as a main-text replication panel or a strong extended-data panel.

### 4. SSC method replication

Artifact:

- `results/autodl_5090/evidence_sprint_20260519_summaries/ssc_method_replication_summary.csv`

Metadata note: several SSC method JSON files record `dataset_name` as `shd_norm` because the CTC runner kept its default label while receiving the SSC `data_path`. The file paths, scheduler group, and summary table are the authoritative dataset identifiers for this completed block. The runner and scheduler have been patched so future CTC runs can pass `--dataset-name`.

| Method | n | Clean | Accuracy AUC | Mean nonzero TIUS | Readout |
|---|---:|---:|---:|---:|---|
| h256_CE_spike | 3 | 0.2528 +/- 0.0176 | 0.0754 | 0.5427 | Competitive baseline. |
| h256_CTC_tiny | 3 | 0.2336 +/- 0.0037 | 0.0728 | 0.5121 | Worse clean and AUC; lower TIUS is not enough. |
| h256_jitter_aug | 3 | 0.2534 +/- 0.0093 | 0.0770 | 0.5228 | Best clean/AUC among h256 method checks. |
| h512_CE | 3 | 0.2355 +/- 0.0058 | 0.0705 | 0.5444 | More hidden units did not help at this schedule. |

Interpretation:

- SSC does not support the original combined CTC_tiny as a generally robust timing method.
- The added SSC ablation shows that the counter-entropy-only variant is a stronger method lead than CTC_tiny on this dataset.

### 5. DVS-Gesture count-cache boundary

Artifact:

- `results/autodl_5090/evidence_sprint_20260519_summaries/dvsgesture_count_boundary_summary.csv`

| Model | n | Clean | Shuffle | TIUS shuffle | Accuracy AUC | Readout |
|---|---:|---:|---:|---:|---:|---|
| CountMLP | 3 | 0.6932 +/- 0.0100 | 0.6932 +/- 0.0100 | 0.0000 | 0.6932 | Count-valued frame shortcut is very strong. |
| RecurrentLIFSNN | 3 | 0.6629 +/- 0.0361 | 0.6742 +/- 0.0379 | -0.0198 | 0.6740 | No useful timing sensitivity under this protocol. |
| TemporalGRU | 3 | 0.8548 +/- 0.0022 | 0.8131 +/- 0.0133 | 0.0546 | 0.6972 | Strong clean model, but high shuffle accuracy remains. |

Interpretation:

- DVS-Gesture is a strong boundary case: timing exists, but count/appearance structure dominates.
- It should not be used as a timing-dominant CTC benchmark in this paper.

## Resulting Paper Pivot

Before this sprint:

- The paper could plausibly say CTC-tiny modestly improves robustness in Temporal-SHD.

After this sprint:

- The safer and stronger claim is that the audit protocol detects timing-dominant, mixed, and shortcut-heavy regimes, and it also prevents premature method claims.
- CTC-tiny should move from "main method contribution" to "case study / stress test showing why stronger evidence is needed."
- The simplified ablations can be presented as a mechanism finding: different timing-dominant datasets prefer different one-term regularizers, so the paper should avoid claiming a finished method.
- SSC should become the main independent replication of timing-dominant speech.

## Recommended Next Writing Decisions

- Main title can remain **Timing Is the Resource**.
- Main contribution list should put the causal audit protocol, regime map, SSC replication, and boundary findings ahead of CTC.
- CTC should appear after the audit results as a method stress test: original CTC-tiny is mixed/negative, but simplified ablations reveal a useful mechanism lead.
- Avoid energy claims beyond spike-rate diagnostics.
- No H800 run is currently justified by the evidence gaps.
