# Temporal Speech Summary

## Raw Runs

| Dataset | Model | Seed | Epochs | Clean | Shuffle | Reverse | TIUS Shuffle | TIUS Reverse | Spike Rate | Interpretation |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| shd_norm | temporal_gru | 0 | 20 | 0.5458 | 0.0781 | 0.0720 | 0.9432 | 0.9555 | 1.0000 | Dense temporal baseline confirms learnable timing signal. |
| shd_norm | temporal_gru | 1 | 20 | 0.6239 | 0.0611 | 0.0537 | 0.9807 | 0.9935 | 1.0000 | Dense temporal baseline confirms learnable timing signal. |
| shd_norm | temporal_gru | 2 | 20 | 0.5128 | 0.0598 | 0.0440 | 0.9788 | 1.0131 | 1.0000 | Dense temporal baseline confirms learnable timing signal. |

## Aggregate

| Dataset | Model | Hidden | Epochs | Seeds | Clean | Shuffle | Reverse | TIUS Shuffle | Spike Rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| shd_norm | temporal_gru | 256 | 20 | 0-2 | 0.5608 +/- 0.0571 | 0.0663 +/- 0.0102 | 0.0566 +/- 0.0143 | 0.9676 +/- 0.0211 | 1.0000 +/- 0.0000 |
