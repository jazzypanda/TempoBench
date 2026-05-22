# 5090 Story-Stress Sprint Summary

All 99 scheduled jobs completed successfully. Accuracy AUC is trapezoidal over the available circular-jitter levels; lower mean nonzero TIUS indicates less relative degradation under timing perturbation.

## temporal_shd_ctc_weight_sweep

| Condition | n | Clean | AUC | Shuffle | Reverse | Mean nonzero TIUS | Spike rate | ECE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| combined_cw0p05_ce0p002 | 3 | 0.5092 +/- 0.0236 | 0.1865 +/- 0.0036 | 0.0549 | 0.0737 | 0.4427 | 0.1906 | 0.0496 |
| consistency_only_cw0p2 | 3 | 0.5063 +/- 0.0125 | 0.1768 +/- 0.0172 | 0.0492 | 0.0680 | 0.4528 | 0.2069 | 0.0473 |
| counter_only_ce0p02 | 3 | 0.4974 +/- 0.0230 | 0.1756 +/- 0.0113 | 0.0545 | 0.0680 | 0.4572 | 0.2031 | 0.0403 |
| combined_cw0p1_ce0p001 | 3 | 0.5136 +/- 0.0227 | 0.1746 +/- 0.0092 | 0.0594 | 0.0692 | 0.4695 | 0.2468 | 0.0651 |
| counter_only_ce0p002 | 3 | 0.4790 +/- 0.0154 | 0.1718 +/- 0.0050 | 0.0558 | 0.0887 | 0.4465 | 0.1671 | 0.0529 |
| consistency_only_cw0p02 | 3 | 0.4794 +/- 0.0195 | 0.1696 +/- 0.0094 | 0.0545 | 0.0566 | 0.4408 | 0.2511 | 0.0526 |
| combined_cw0p05_ce0p001 | 3 | 0.4807 +/- 0.0309 | 0.1693 +/- 0.0180 | 0.0590 | 0.0814 | 0.4763 | 0.2536 | 0.0487 |
| consistency_only_cw0p01 | 3 | 0.5039 +/- 0.0165 | 0.1665 +/- 0.0056 | 0.0619 | 0.0672 | 0.4894 | 0.2078 | 0.0512 |
| counter_only_ce0p01 | 3 | 0.4847 +/- 0.0085 | 0.1646 +/- 0.0232 | 0.0492 | 0.0696 | 0.4789 | 0.1771 | 0.0483 |
| consistency_only_cw0p1 | 3 | 0.4835 +/- 0.0202 | 0.1599 +/- 0.0250 | 0.0529 | 0.0822 | 0.4920 | 0.2585 | 0.0376 |
| counter_only_ce0p001 | 3 | 0.4823 +/- 0.0185 | 0.1579 +/- 0.0184 | 0.0476 | 0.0659 | 0.4859 | 0.1462 | 0.0389 |

## ssc_ctc_weight_sweep

| Condition | n | Clean | AUC | Shuffle | Reverse | Mean nonzero TIUS | Spike rate | ECE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| combined_cw0p1_ce0p001 | 3 | 0.2555 +/- 0.0054 | 0.0798 +/- 0.0053 | 0.0290 | 0.0620 | 0.5085 | 0.3913 | 0.0214 |
| counter_only_ce0p01 | 3 | 0.2487 +/- 0.0117 | 0.0793 +/- 0.0015 | 0.0299 | 0.0612 | 0.5046 | 0.3941 | 0.0234 |
| combined_cw0p05_ce0p001 | 3 | 0.2574 +/- 0.0044 | 0.0777 +/- 0.0023 | 0.0302 | 0.0704 | 0.5254 | 0.3950 | 0.0221 |
| consistency_only_cw0p1 | 3 | 0.2570 +/- 0.0142 | 0.0776 +/- 0.0027 | 0.0267 | 0.0718 | 0.5156 | 0.3895 | 0.0210 |
| combined_cw0p05_ce0p002 | 3 | 0.2374 +/- 0.0045 | 0.0765 +/- 0.0033 | 0.0309 | 0.0640 | 0.5145 | 0.3954 | 0.0197 |
| consistency_only_cw0p01 | 3 | 0.2462 +/- 0.0156 | 0.0754 +/- 0.0054 | 0.0287 | 0.0675 | 0.5256 | 0.3848 | 0.0161 |
| consistency_only_cw0p02 | 3 | 0.2505 +/- 0.0157 | 0.0751 +/- 0.0011 | 0.0284 | 0.0619 | 0.5307 | 0.4001 | 0.0219 |
| consistency_only_cw0p2 | 3 | 0.2457 +/- 0.0041 | 0.0737 +/- 0.0022 | 0.0260 | 0.0691 | 0.5331 | 0.3929 | 0.0232 |
| counter_only_ce0p001 | 3 | 0.2439 +/- 0.0032 | 0.0725 +/- 0.0015 | 0.0291 | 0.0705 | 0.5371 | 0.3887 | 0.0234 |
| counter_only_ce0p02 | 3 | 0.2464 +/- 0.0133 | 0.0724 +/- 0.0058 | 0.0303 | 0.0638 | 0.5478 | 0.3831 | 0.0134 |
| counter_only_ce0p002 | 3 | 0.2466 +/- 0.0162 | 0.0709 +/- 0.0077 | 0.0273 | 0.0716 | 0.5571 | 0.3885 | 0.0180 |

## ssc_capacity_40ep

| Condition | n | Clean | AUC | Shuffle | Reverse | Mean nonzero TIUS | Spike rate | ECE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| jitter_aug | 3 | 0.2813 +/- 0.0058 | 0.0810 +/- 0.0047 | 0.0342 | 0.0648 | 0.5426 | 0.4229 | 0.0290 |
| CTC_no_KL | 3 | 0.2952 +/- 0.0012 | 0.0796 +/- 0.0049 | 0.0342 | 0.0640 | 0.5608 | 0.4296 | 0.0192 |
| CTC_no_counter | 3 | 0.2905 +/- 0.0104 | 0.0788 +/- 0.0015 | 0.0301 | 0.0632 | 0.5561 | 0.4372 | 0.0202 |
| CE_spike | 3 | 0.2813 +/- 0.0103 | 0.0759 +/- 0.0023 | 0.0312 | 0.0726 | 0.5772 | 0.4144 | 0.0261 |
| CE | 3 | 0.2742 +/- 0.0194 | 0.0733 +/- 0.0016 | 0.0297 | 0.0655 | 0.5833 | 0.4196 | 0.0332 |

## dvsgesture_resolution_boundary

| Condition | n | Clean | AUC | Shuffle | Reverse | Mean nonzero TIUS | Spike rate | ECE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| t10_count | 3 | 0.7020 +/- 0.0122 | 0.7020 +/- 0.0122 | 0.7020 | 0.7020 | 0.0000 | 19.1885 | 0.2846 |
| t10_gru | 3 | 0.7210 +/- 0.0327 | 0.6884 +/- 0.0266 | 0.7109 | 0.7109 | 0.0547 | 1.0000 | 0.0685 |
| t10_reclif | 3 | 0.6528 +/- 0.0252 | 0.6562 +/- 0.0288 | 0.6591 | 0.6566 | -0.0061 | 0.5002 | 0.3418 |
| t40_count | 3 | 0.6919 +/- 0.0228 | 0.6919 +/- 0.0228 | 0.6919 | 0.6919 | 0.0000 | 4.9852 | 0.3014 |
| t40_gru | 3 | 0.8674 +/- 0.0038 | 0.5926 +/- 0.0060 | 0.8535 | 0.6237 | 0.3504 | 1.0000 | 0.0643 |
| t40_reclif | 3 | 0.6540 +/- 0.0266 | 0.6531 +/- 0.0291 | 0.6667 | 0.6591 | 0.0011 | 0.4947 | 0.3424 |

## Highlights

- temporal_shd_ctc_weight_sweep: best AUC = combined_cw0p05_ce0p002 (0.1865, clean 0.5092); best clean = combined_cw0p1_ce0p001 (0.5136, AUC 0.1746).
- ssc_ctc_weight_sweep: best AUC = combined_cw0p1_ce0p001 (0.0798, clean 0.2555); best clean = combined_cw0p05_ce0p001 (0.2574, AUC 0.0777).
- ssc_capacity_40ep: best AUC = jitter_aug (0.0810, clean 0.2813); best clean = CTC_no_KL (0.2952, AUC 0.0796).
- dvsgesture_resolution_boundary: all T=10/T=40 count-cache audits completed; compare CountMLP invariance and temporal-model shuffle gaps before making boundary claims.
