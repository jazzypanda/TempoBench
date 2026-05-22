# Temporal Speech Summary

## Raw Runs

| Dataset | Model | Seed | Epochs | Clean | Shuffle | Reverse | TIUS Shuffle | TIUS Reverse | Spike Rate | Interpretation |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| nmnist_smoke | count_mlp | 0 | 1 | 0.2188 | 0.2188 | 0.2188 | 0.0000 | 0.0000 | 0.3649 | Timing-invariant count baseline. |
| nmnist_smoke | recurrent_lif_snn | 0 | 1 | 0.0625 | 0.0625 | 0.0625 | 0.0000 | 0.0000 | 0.3349 | Exploratory. |

## Aggregate

| Dataset | Model | Hidden | Epochs | Seeds | Clean | Shuffle | Reverse | TIUS Shuffle | Spike Rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| nmnist_smoke | count_mlp | 256 | 1 | 0 | 0.2188 | 0.2188 | 0.2188 | 0.0000 | 0.3649 |
| nmnist_smoke | recurrent_lif_snn | 128 | 1 | 0 | 0.0625 | 0.0625 | 0.0625 | 0.0000 | 0.3349 |
