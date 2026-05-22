# Synthetic MVP Summary

| Task | Model | Clean | Shuffle | Reverse | TIUS Shuffle | Spike Rate | Interpretation |
|---|---|---:|---:|---:|---:|---:|---|
| coincidence_code | count_mlp | 0.237 | 0.237 | 0.237 | 0.000 | 0.025 | Count baseline near chance. |
| coincidence_code | lif_snn | 0.524 | 0.256 | 0.041 | 0.978 | 0.052 | Timing destruction collapses performance. |
| interval_code | count_mlp | 0.234 | 0.234 | 0.234 | 0.000 | 0.040 | Count baseline near chance. |
| interval_code | lif_snn | 0.354 | 0.241 | 0.244 | 1.082 | 0.055 | Timing destruction collapses performance. |
| polychrony_code | count_mlp | 0.222 | 0.222 | 0.222 | 0.000 | 0.017 | Count baseline near chance. |
| polychrony_code | lif_snn | 0.593 | 0.259 | 0.015 | 0.975 | 0.049 | Timing destruction collapses performance. |
| rate_only | count_mlp | 1.000 | 1.000 | 1.000 | 0.000 | 0.096 | Timing not required. |
| rate_only | lif_snn | 1.000 | 1.000 | 1.000 | 0.000 | 0.146 | Timing not required. |
