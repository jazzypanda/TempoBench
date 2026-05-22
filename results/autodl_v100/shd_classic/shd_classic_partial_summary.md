# Temporal Speech Summary

## Raw Runs

| Dataset | Model | Seed | Epochs | Clean | Shuffle | Reverse | TIUS Shuffle | TIUS Reverse | Spike Rate | Interpretation |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| shd_classic | count_mlp | 0 | 20 | 0.5322 | 0.5322 | 0.5322 | 0.0000 | 0.0000 | 0.1175 | Timing-invariant count baseline. |
| shd_classic | count_mlp | 1 | 20 | 0.5340 | 0.5340 | 0.5340 | 0.0000 | 0.0000 | 0.1175 | Timing-invariant count baseline. |
| shd_classic | count_mlp | 2 | 20 | 0.5512 | 0.5512 | 0.5512 | 0.0000 | 0.0000 | 0.1175 | Timing-invariant count baseline. |
| shd_classic | temporal_gru | 0 | 20 | 0.8679 | 0.2270 | 0.1643 | 0.7836 | 0.8602 | 1.0000 | Dense temporal baseline confirms learnable timing signal. |
| shd_classic | temporal_gru | 1 | 20 | 0.8432 | 0.2690 | 0.1979 | 0.7239 | 0.8136 | 1.0000 | Dense temporal baseline confirms learnable timing signal. |
| shd_classic | temporal_gru | 2 | 20 | 0.8445 | 0.2668 | 0.1621 | 0.7272 | 0.8589 | 1.0000 | Dense temporal baseline confirms learnable timing signal. |

## Aggregate

| Dataset | Model | Hidden | Epochs | Seeds | Clean | Shuffle | Reverse | TIUS Shuffle | Spike Rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| shd_classic | count_mlp | 512 | 20 | 0-2 | 0.5392 +/- 0.0105 | 0.5392 +/- 0.0105 | 0.5392 +/- 0.0105 | 0.0000 +/- 0.0000 | 0.1175 +/- 0.0000 |
| shd_classic | temporal_gru | 256 | 20 | 0-2 | 0.8519 +/- 0.0139 | 0.2543 +/- 0.0236 | 0.1748 +/- 0.0200 | 0.7449 +/- 0.0335 | 1.0000 +/- 0.0000 |
