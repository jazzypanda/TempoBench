# Temporal Speech Summary

## Raw Runs

| Dataset | Model | Seed | Epochs | Clean | Shuffle | Reverse | TIUS Shuffle | TIUS Reverse | Spike Rate | Interpretation |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| dvsgesture_binary_t20_s4 | count_mlp | 0 | 30 | 0.6402 | 0.6402 | 0.6402 | 0.0000 | 0.0000 | 0.5300 | Timing-invariant count baseline. |
| dvsgesture_binary_t20_s4 | count_mlp | 1 | 30 | 0.6629 | 0.6629 | 0.6629 | 0.0000 | 0.0000 | 0.5300 | Timing-invariant count baseline. |
| dvsgesture_binary_t20_s4 | count_mlp | 2 | 30 | 0.5909 | 0.5909 | 0.5909 | 0.0000 | 0.0000 | 0.5300 | Timing-invariant count baseline. |
| dvsgesture_binary_t20_s4 | recurrent_lif_snn | 0 | 30 | 0.6894 | 0.6705 | 0.6515 | 0.0316 | 0.0633 | 0.2854 | Exploratory. |
| dvsgesture_binary_t20_s4 | recurrent_lif_snn | 1 | 30 | 0.6932 | 0.6667 | 0.6553 | 0.0440 | 0.0629 | 0.2764 | Exploratory. |
| dvsgesture_binary_t20_s4 | recurrent_lif_snn | 2 | 30 | 0.6970 | 0.6667 | 0.6629 | 0.0500 | 0.0563 | 0.3128 | Exploratory. |
| dvsgesture_binary_t20_s4 | temporal_gru | 0 | 30 | 0.7197 | 0.6364 | 0.5985 | 0.1325 | 0.1928 | 1.0000 | Exploratory. |
| dvsgesture_binary_t20_s4 | temporal_gru | 1 | 30 | 0.7765 | 0.7083 | 0.6136 | 0.0994 | 0.2376 | 1.0000 | Exploratory. |
| dvsgesture_binary_t20_s4 | temporal_gru | 2 | 30 | 0.7197 | 0.6515 | 0.6061 | 0.1084 | 0.1807 | 1.0000 | Exploratory. |

## Aggregate

| Dataset | Model | Hidden | Epochs | Seeds | Clean | Shuffle | Reverse | TIUS Shuffle | Spike Rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| dvsgesture_binary_t20_s4 | count_mlp | 512 | 30 | 0-2 | 0.6313 +/- 0.0368 | 0.6313 +/- 0.0368 | 0.6313 +/- 0.0368 | 0.0000 +/- 0.0000 | 0.5300 +/- 0.0000 |
| dvsgesture_binary_t20_s4 | recurrent_lif_snn | 512 | 30 | 0-2 | 0.6932 +/- 0.0038 | 0.6679 +/- 0.0022 | 0.6566 +/- 0.0058 | 0.0419 +/- 0.0094 | 0.2915 +/- 0.0190 |
| dvsgesture_binary_t20_s4 | temporal_gru | 256 | 30 | 0-2 | 0.7386 +/- 0.0328 | 0.6654 +/- 0.0379 | 0.6061 +/- 0.0076 | 0.1135 +/- 0.0171 | 1.0000 +/- 0.0000 |
