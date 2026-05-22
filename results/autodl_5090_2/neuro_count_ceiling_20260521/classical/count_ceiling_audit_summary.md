# NC-E1 Count-Ceiling Audit Summary

Generated: 2026-05-21T12:32:30.160992+00:00

Selection rule: best configuration per dataset is selected by validation accuracy only.

## Validation-Selected Count Ceilings

| Dataset | Model | Transform | n | Chance | Temporal clean | Val acc | Test acc | Balanced acc | R_count | Manuscript action |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Classic SHD | classical/hist_gradient_boosting | raw | 1 | 0.0500 | 0.7666 | 0.7918 | 0.5548 | 0.5494 | 0.704 | red: rewrite regime label |
| DVS-Gesture binary T20/s4 | classical/linear_svc | raw | 1 | 0.0909 | 0.6932 | 0.7152 | 0.6477 | 0.6477 | 0.925 | red: rewrite regime label |
| SSC | classical/hist_gradient_boosting | raw | 1 | 0.0286 | 0.2459 | 0.0267 | 0.0241 | 0.0286 | -0.021 | green: timing-dominant language allowed |
| Temporal-SHD | classical/hist_gradient_boosting | raw | 1 | 0.0500 | 0.4758 | 0.0354 | 0.0537 | 0.0500 | 0.009 | green: timing-dominant language allowed |

## All Configurations

| Dataset | Phase | Family | Model | Transform | n | Val acc | Test acc | R_count |
|---|---|---|---|---:|---:|---:|---:|---:|
| Classic SHD | classical | classical | hist_gradient_boosting | raw | 1 | 0.7918 | 0.5548 | 0.704 |
| Classic SHD | classical | classical | hist_gradient_boosting | log1p | 1 | 0.7918 | 0.5548 | 0.704 |
| Classic SHD | classical | classical | hist_gradient_boosting | zscore | 1 | 0.7918 | 0.5548 | 0.704 |
| Classic SHD | classical | classical | random_forest | raw | 1 | 0.7543 | 0.5384 | 0.682 |
| Classic SHD | classical | classical | random_forest | log1p | 1 | 0.7543 | 0.5340 | 0.675 |
| Classic SHD | classical | classical | random_forest | zscore | 1 | 0.7535 | 0.5345 | 0.676 |
| Classic SHD | classical | classical | hist_gradient_boosting | l1 | 1 | 0.7527 | 0.5208 | 0.657 |
| Classic SHD | classical | classical | hist_gradient_boosting | l2 | 1 | 0.7249 | 0.5314 | 0.672 |
| Classic SHD | classical | classical | random_forest | l1 | 1 | 0.6955 | 0.4642 | 0.578 |
| Classic SHD | classical | classical | random_forest | l2 | 1 | 0.6857 | 0.4779 | 0.597 |
| Classic SHD | classical | classical | logreg | zscore | 1 | 0.5739 | 0.4890 | 0.613 |
| Classic SHD | classical | classical | logreg | log1p | 1 | 0.5290 | 0.4576 | 0.569 |
| Classic SHD | classical | classical | linear_svc | l2 | 1 | 0.5029 | 0.3472 | 0.415 |
| Classic SHD | classical | classical | logreg | raw | 1 | 0.4865 | 0.4130 | 0.507 |
| Classic SHD | classical | classical | ridge | l2 | 1 | 0.4106 | 0.2849 | 0.328 |
| Classic SHD | classical | classical | logreg | l2 | 1 | 0.4049 | 0.3640 | 0.438 |
| Classic SHD | classical | classical | ridge | raw | 1 | 0.4016 | 0.3087 | 0.361 |
| Classic SHD | classical | classical | ridge | zscore | 1 | 0.4016 | 0.3096 | 0.362 |
| Classic SHD | classical | classical | linear_svc | log1p | 1 | 0.3935 | 0.3379 | 0.402 |
| Classic SHD | classical | classical | ridge | log1p | 1 | 0.3935 | 0.3101 | 0.363 |
| Classic SHD | classical | classical | linear_svc | zscore | 1 | 0.3845 | 0.3136 | 0.368 |
| Classic SHD | classical | classical | linear_svc | raw | 1 | 0.3706 | 0.3167 | 0.372 |
| Classic SHD | classical | classical | linear_svc | l1 | 1 | 0.2204 | 0.2186 | 0.235 |
| Classic SHD | classical | classical | ridge | l1 | 1 | 0.2000 | 0.2045 | 0.216 |
| Classic SHD | classical | classical | logreg | l1 | 1 | 0.1176 | 0.1343 | 0.118 |
| DVS-Gesture binary T20/s4 | classical | classical | linear_svc | raw | 1 | 0.7152 | 0.6477 | 0.925 |
| DVS-Gesture binary T20/s4 | classical | classical | logreg | raw | 1 | 0.7030 | 0.7083 | 1.025 |
| DVS-Gesture binary T20/s4 | classical | classical | hist_gradient_boosting | raw | 1 | 0.6848 | 0.6477 | 0.925 |
| DVS-Gesture binary T20/s4 | classical | classical | hist_gradient_boosting | log1p | 1 | 0.6848 | 0.6477 | 0.925 |
| DVS-Gesture binary T20/s4 | classical | classical | hist_gradient_boosting | zscore | 1 | 0.6848 | 0.6477 | 0.925 |
| DVS-Gesture binary T20/s4 | classical | classical | logreg | zscore | 1 | 0.6848 | 0.6780 | 0.975 |
| DVS-Gesture binary T20/s4 | classical | classical | hist_gradient_boosting | l1 | 1 | 0.6545 | 0.6364 | 0.906 |
| DVS-Gesture binary T20/s4 | classical | classical | logreg | log1p | 1 | 0.6485 | 0.5947 | 0.836 |
| DVS-Gesture binary T20/s4 | classical | classical | linear_svc | l2 | 1 | 0.6424 | 0.6439 | 0.918 |
| DVS-Gesture binary T20/s4 | classical | classical | random_forest | log1p | 1 | 0.6364 | 0.6818 | 0.981 |
| DVS-Gesture binary T20/s4 | classical | classical | random_forest | l2 | 1 | 0.6364 | 0.6515 | 0.931 |
| DVS-Gesture binary T20/s4 | classical | classical | random_forest | raw | 1 | 0.6242 | 0.6742 | 0.969 |
| DVS-Gesture binary T20/s4 | classical | classical | random_forest | zscore | 1 | 0.6242 | 0.6667 | 0.956 |
| DVS-Gesture binary T20/s4 | classical | classical | hist_gradient_boosting | l2 | 1 | 0.6182 | 0.6818 | 0.981 |
| DVS-Gesture binary T20/s4 | classical | classical | linear_svc | log1p | 1 | 0.6121 | 0.5568 | 0.774 |
| DVS-Gesture binary T20/s4 | classical | classical | random_forest | l1 | 1 | 0.6121 | 0.6402 | 0.912 |
| DVS-Gesture binary T20/s4 | classical | classical | ridge | l2 | 1 | 0.5758 | 0.6023 | 0.849 |
| DVS-Gesture binary T20/s4 | classical | classical | linear_svc | zscore | 1 | 0.5636 | 0.5417 | 0.748 |
| DVS-Gesture binary T20/s4 | classical | classical | logreg | l2 | 1 | 0.5273 | 0.5568 | 0.774 |
| DVS-Gesture binary T20/s4 | classical | classical | ridge | raw | 1 | 0.5212 | 0.4621 | 0.616 |
| DVS-Gesture binary T20/s4 | classical | classical | ridge | zscore | 1 | 0.5030 | 0.4583 | 0.610 |
| DVS-Gesture binary T20/s4 | classical | classical | linear_svc | l1 | 1 | 0.4545 | 0.4318 | 0.566 |
| DVS-Gesture binary T20/s4 | classical | classical | ridge | log1p | 1 | 0.4242 | 0.4053 | 0.522 |
| DVS-Gesture binary T20/s4 | classical | classical | logreg | l1 | 1 | 0.4000 | 0.3977 | 0.509 |
| DVS-Gesture binary T20/s4 | classical | classical | ridge | l1 | 1 | 0.4000 | 0.3939 | 0.503 |
| SSC | classical | classical | hist_gradient_boosting | raw | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | hist_gradient_boosting | log1p | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | hist_gradient_boosting | zscore | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | hist_gradient_boosting | l1 | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | hist_gradient_boosting | l2 | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | linear_svc | raw | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | linear_svc | log1p | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | linear_svc | zscore | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | linear_svc | l1 | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | linear_svc | l2 | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | logreg | raw | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | logreg | log1p | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | logreg | zscore | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | logreg | l1 | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | logreg | l2 | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | ridge | raw | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | ridge | log1p | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | ridge | zscore | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | ridge | l1 | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | ridge | l2 | 1 | 0.0267 | 0.0241 | -0.021 |
| SSC | classical | classical | random_forest | raw | 1 | 0.0251 | 0.0284 | -0.001 |
| SSC | classical | classical | random_forest | log1p | 1 | 0.0251 | 0.0284 | -0.001 |
| SSC | classical | classical | random_forest | zscore | 1 | 0.0251 | 0.0284 | -0.001 |
| SSC | classical | classical | random_forest | l1 | 1 | 0.0251 | 0.0284 | -0.001 |
| SSC | classical | classical | random_forest | l2 | 1 | 0.0251 | 0.0284 | -0.001 |
| Temporal-SHD | classical | classical | hist_gradient_boosting | raw | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | hist_gradient_boosting | log1p | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | hist_gradient_boosting | zscore | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | hist_gradient_boosting | l1 | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | hist_gradient_boosting | l2 | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | linear_svc | raw | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | linear_svc | log1p | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | linear_svc | zscore | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | linear_svc | l1 | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | linear_svc | l2 | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | logreg | raw | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | logreg | log1p | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | logreg | zscore | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | logreg | l1 | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | logreg | l2 | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | random_forest | raw | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | random_forest | log1p | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | random_forest | zscore | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | random_forest | l1 | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | random_forest | l2 | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | ridge | raw | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | ridge | log1p | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | ridge | zscore | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | ridge | l1 | 1 | 0.0354 | 0.0537 | 0.009 |
| Temporal-SHD | classical | classical | ridge | l2 | 1 | 0.0354 | 0.0537 | 0.009 |
