# Temporal Speech Summary

## Raw Runs

| Dataset | Model | Seed | Epochs | Clean | Shuffle | Reverse | TIUS Shuffle | TIUS Reverse | Spike Rate | Interpretation |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| shd_norm | recurrent_lif_snn | 0 | 20 | 0.4640 | 0.0562 | 0.0806 | 0.9851 | 0.9261 | 0.0686 | Timing perturbation removes most of the SNN gain. |
| shd_norm | recurrent_lif_snn | 1 | 20 | 0.4762 | 0.0488 | 0.0904 | 1.0027 | 0.9053 | 0.0775 | Timing perturbation removes most of the SNN gain. |
| shd_norm | recurrent_lif_snn | 2 | 20 | 0.4872 | 0.0635 | 0.0549 | 0.9691 | 0.9887 | 0.1988 | Timing perturbation removes most of the SNN gain. |

## Aggregate

| Dataset | Model | Hidden | Epochs | Seeds | Clean | Shuffle | Reverse | TIUS Shuffle | Spike Rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| shd_norm | recurrent_lif_snn | 256 | 20 | 0-2 | 0.4758 +/- 0.0116 | 0.0562 +/- 0.0073 | 0.0753 +/- 0.0183 | 0.9857 +/- 0.0168 | 0.1150 +/- 0.0728 |
