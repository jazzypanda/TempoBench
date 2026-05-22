# NC-E1 Count-Ceiling Audit Summary

Generated: 2026-05-21T12:32:09.065392+00:00

Selection rule: best configuration per dataset is selected by validation accuracy only.

## Validation-Selected Count Ceilings

| Dataset | Model | Transform | n | Chance | Temporal clean | Val acc | Test acc | Balanced acc | R_count | Manuscript action |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Classic SHD | neural/residual_4x1024 | l2 | 8 | 0.0500 | 0.7666 | 0.8778 +/- 0.0065 | 0.5502 +/- 0.0074 | 0.5453 +/- 0.0074 | 0.698 | red: rewrite regime label |
| DVS-Gesture binary T20/s4 | neural/wide_2x2048 | zscore | 1 | 0.0909 | 0.6932 | 0.7758 | 0.7008 | 0.7008 | 1.013 | red: rewrite regime label |
| SSC | neural/residual_4x1024 | raw | 1 | 0.0286 | 0.2459 | 0.0328 | 0.0279 | 0.0286 | -0.003 | green: timing-dominant language allowed |
| Temporal-SHD | neural/compact_2x1024_ln | raw | 1 | 0.0500 | 0.4758 | 0.0623 | 0.0537 | 0.0500 | 0.009 | green: timing-dominant language allowed |

## All Configurations

| Dataset | Phase | Family | Model | Transform | n | Val acc | Test acc | R_count |
|---|---|---|---|---:|---:|---:|---:|---:|
| Classic SHD | formal | neural | residual_4x1024 | l2 | 8 | 0.8778 +/- 0.0065 | 0.5502 +/- 0.0074 | 0.698 |
| Classic SHD | formal | neural | compact_2x1024_ln | l2 | 8 | 0.8755 +/- 0.0050 | 0.5629 +/- 0.0043 | 0.716 |
| Classic SHD | formal | neural | compact_2x1024_ln | raw | 8 | 0.8744 +/- 0.0066 | 0.5589 +/- 0.0069 | 0.710 |
| Classic SHD | pilot | neural | residual_4x1024 | l2 | 1 | 0.8465 | 0.5521 | 0.701 |
| Classic SHD | pilot | neural | compact_2x1024_ln | l2 | 1 | 0.8408 | 0.5455 | 0.691 |
| Classic SHD | pilot | neural | compact_2x1024_ln | raw | 1 | 0.8392 | 0.5543 | 0.704 |
| Classic SHD | pilot | neural | residual_4x1024 | zscore | 1 | 0.8367 | 0.6042 | 0.773 |
| Classic SHD | pilot | neural | wide_2x2048 | zscore | 1 | 0.8335 | 0.6157 | 0.789 |
| Classic SHD | pilot | neural | compact_2x1024 | zscore | 1 | 0.8318 | 0.6210 | 0.797 |
| Classic SHD | pilot | neural | compact_2x1024 | raw | 1 | 0.8008 | 0.5358 | 0.678 |
| Classic SHD | pilot | neural | wide_2x2048 | raw | 1 | 0.7976 | 0.5428 | 0.688 |
| Classic SHD | pilot | neural | compact_2x1024_ln | zscore | 1 | 0.7812 | 0.5892 | 0.752 |
| Classic SHD | pilot | neural | residual_4x1024 | raw | 1 | 0.7780 | 0.6162 | 0.790 |
| Classic SHD | pilot | neural | residual_4x1024 | log1p | 1 | 0.7412 | 0.6011 | 0.769 |
| Classic SHD | pilot | neural | compact_2x1024_ln | log1p | 1 | 0.7396 | 0.5380 | 0.681 |
| Classic SHD | pilot | neural | compact_2x1024 | log1p | 1 | 0.6735 | 0.5230 | 0.660 |
| Classic SHD | pilot | neural | wide_2x2048 | l2 | 1 | 0.6653 | 0.5389 | 0.682 |
| Classic SHD | pilot | neural | wide_2x2048 | log1p | 1 | 0.6604 | 0.5349 | 0.677 |
| Classic SHD | pilot | neural | compact_2x1024 | l2 | 1 | 0.6114 | 0.5239 | 0.661 |
| DVS-Gesture binary T20/s4 | pilot | neural | wide_2x2048 | zscore | 1 | 0.7758 | 0.7008 | 1.013 |
| DVS-Gesture binary T20/s4 | pilot | neural | compact_2x1024 | zscore | 1 | 0.7576 | 0.6818 | 0.981 |
| DVS-Gesture binary T20/s4 | pilot | neural | compact_2x1024_ln | zscore | 1 | 0.7455 | 0.6970 | 1.006 |
| DVS-Gesture binary T20/s4 | formal | neural | compact_2x1024 | zscore | 8 | 0.7424 +/- 0.0188 | 0.6790 +/- 0.0107 | 0.976 |
| DVS-Gesture binary T20/s4 | formal | neural | wide_2x2048 | zscore | 8 | 0.7424 +/- 0.0149 | 0.6866 +/- 0.0082 | 0.989 |
| DVS-Gesture binary T20/s4 | formal | neural | compact_2x1024_ln | zscore | 8 | 0.7394 +/- 0.0133 | 0.6866 +/- 0.0175 | 0.989 |
| DVS-Gesture binary T20/s4 | pilot | neural | residual_4x1024 | zscore | 1 | 0.7394 | 0.6629 | 0.950 |
| DVS-Gesture binary T20/s4 | pilot | neural | compact_2x1024_ln | raw | 1 | 0.5818 | 0.6174 | 0.874 |
| DVS-Gesture binary T20/s4 | pilot | neural | compact_2x1024_ln | l2 | 1 | 0.5697 | 0.6136 | 0.868 |
| DVS-Gesture binary T20/s4 | pilot | neural | compact_2x1024 | l2 | 1 | 0.5576 | 0.5682 | 0.792 |
| DVS-Gesture binary T20/s4 | pilot | neural | wide_2x2048 | l2 | 1 | 0.5576 | 0.5720 | 0.799 |
| DVS-Gesture binary T20/s4 | pilot | neural | wide_2x2048 | raw | 1 | 0.5333 | 0.5038 | 0.686 |
| DVS-Gesture binary T20/s4 | pilot | neural | residual_4x1024 | l2 | 1 | 0.5152 | 0.4773 | 0.641 |
| DVS-Gesture binary T20/s4 | pilot | neural | compact_2x1024 | raw | 1 | 0.4364 | 0.4621 | 0.616 |
| DVS-Gesture binary T20/s4 | pilot | neural | compact_2x1024 | log1p | 1 | 0.4364 | 0.4318 | 0.566 |
| DVS-Gesture binary T20/s4 | pilot | neural | wide_2x2048 | log1p | 1 | 0.3576 | 0.3561 | 0.440 |
| DVS-Gesture binary T20/s4 | pilot | neural | residual_4x1024 | log1p | 1 | 0.3515 | 0.3712 | 0.465 |
| DVS-Gesture binary T20/s4 | pilot | neural | residual_4x1024 | raw | 1 | 0.3091 | 0.2462 | 0.258 |
| DVS-Gesture binary T20/s4 | pilot | neural | compact_2x1024_ln | log1p | 1 | 0.2667 | 0.2500 | 0.264 |
| SSC | pilot | neural | residual_4x1024 | raw | 1 | 0.0328 | 0.0279 | -0.003 |
| SSC | pilot | neural | compact_2x1024_ln | raw | 1 | 0.0317 | 0.0261 | -0.011 |
| SSC | pilot | neural | compact_2x1024_ln | log1p | 1 | 0.0317 | 0.0261 | -0.011 |
| SSC | pilot | neural | wide_2x2048 | raw | 1 | 0.0317 | 0.0261 | -0.011 |
| SSC | formal | neural | compact_2x1024_ln | raw | 8 | 0.0314 +/- 0.0003 | 0.0274 +/- 0.0015 | -0.005 |
| SSC | formal | neural | compact_2x1024_ln | log1p | 8 | 0.0313 +/- 0.0002 | 0.0280 +/- 0.0016 | -0.003 |
| SSC | formal | neural | residual_4x1024 | raw | 8 | 0.0313 +/- 0.0005 | 0.0284 +/- 0.0014 | -0.001 |
| SSC | pilot | neural | residual_4x1024 | l2 | 1 | 0.0312 | 0.0287 | 0.001 |
| SSC | pilot | neural | compact_2x1024_ln | zscore | 1 | 0.0309 | 0.0276 | -0.005 |
| SSC | pilot | neural | compact_2x1024_ln | l2 | 1 | 0.0309 | 0.0276 | -0.005 |
| SSC | pilot | neural | residual_4x1024 | zscore | 1 | 0.0304 | 0.0294 | 0.004 |
| SSC | pilot | neural | compact_2x1024 | raw | 1 | 0.0300 | 0.0274 | -0.005 |
| SSC | pilot | neural | compact_2x1024 | log1p | 1 | 0.0300 | 0.0274 | -0.005 |
| SSC | pilot | neural | residual_4x1024 | log1p | 1 | 0.0295 | 0.0279 | -0.003 |
| SSC | pilot | neural | compact_2x1024 | zscore | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | pilot | neural | compact_2x1024 | l2 | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | pilot | neural | wide_2x2048 | log1p | 1 | 0.0267 | 0.0257 | -0.013 |
| SSC | pilot | neural | wide_2x2048 | zscore | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | pilot | neural | wide_2x2048 | l2 | 1 | 0.0267 | 0.0241 | -0.021 |
| Temporal-SHD | pilot | neural | compact_2x1024_ln | raw | 1 | 0.0623 | 0.0537 | 0.009 |
| Temporal-SHD | pilot | neural | compact_2x1024_ln | log1p | 1 | 0.0623 | 0.0537 | 0.009 |
| Temporal-SHD | pilot | neural | compact_2x1024_ln | zscore | 1 | 0.0623 | 0.0537 | 0.009 |
| Temporal-SHD | pilot | neural | compact_2x1024_ln | l2 | 1 | 0.0623 | 0.0537 | 0.009 |
| Temporal-SHD | pilot | neural | residual_4x1024 | log1p | 1 | 0.0611 | 0.0501 | 0.000 |
| Temporal-SHD | pilot | neural | residual_4x1024 | zscore | 1 | 0.0611 | 0.0623 | 0.029 |
| Temporal-SHD | pilot | neural | residual_4x1024 | l2 | 1 | 0.0611 | 0.0501 | 0.000 |
| Temporal-SHD | pilot | neural | residual_4x1024 | raw | 1 | 0.0598 | 0.0476 | -0.006 |
| Temporal-SHD | formal | neural | compact_2x1024_ln | raw | 8 | 0.0598 +/- 0.0021 | 0.0510 +/- 0.0021 | 0.002 |
| Temporal-SHD | formal | neural | compact_2x1024_ln | zscore | 8 | 0.0598 +/- 0.0020 | 0.0499 +/- 0.0024 | -0.000 |
| Temporal-SHD | formal | neural | compact_2x1024_ln | log1p | 8 | 0.0597 +/- 0.0020 | 0.0505 +/- 0.0020 | 0.001 |
| Temporal-SHD | pilot | neural | wide_2x2048 | log1p | 1 | 0.0562 | 0.0476 | -0.006 |
| Temporal-SHD | pilot | neural | wide_2x2048 | raw | 1 | 0.0549 | 0.0464 | -0.008 |
| Temporal-SHD | pilot | neural | compact_2x1024 | raw | 1 | 0.0525 | 0.0488 | -0.003 |
| Temporal-SHD | pilot | neural | compact_2x1024 | log1p | 1 | 0.0513 | 0.0415 | -0.020 |
| Temporal-SHD | pilot | neural | compact_2x1024 | zscore | 1 | 0.0513 | 0.0415 | -0.020 |
| Temporal-SHD | pilot | neural | compact_2x1024 | l2 | 1 | 0.0513 | 0.0415 | -0.020 |
| Temporal-SHD | pilot | neural | wide_2x2048 | l2 | 1 | 0.0513 | 0.0415 | -0.020 |
| Temporal-SHD | pilot | neural | wide_2x2048 | zscore | 1 | 0.0476 | 0.0476 | -0.006 |
