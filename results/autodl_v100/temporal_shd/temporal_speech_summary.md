# Temporal Speech Summary

## Raw Runs

| Dataset | Model | Seed | Epochs | Clean | Shuffle | Reverse | TIUS Shuffle | TIUS Reverse | Spike Rate | Interpretation |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| shd_norm | count_mlp | 0 | 1 | 0.0469 | 0.0469 | 0.0469 | 0.0000 | 0.0000 | 0.0210 | Timing-invariant count baseline. |
| shd_norm | count_mlp | 0 | 5 | 0.0537 | 0.0537 | 0.0537 | 0.0000 | 0.0000 | 0.0210 | Timing-invariant count baseline. |
| shd_norm | count_mlp | 0 | 20 | 0.0537 | 0.0537 | 0.0537 | 0.0000 | 0.0000 | 0.0210 | Timing-invariant count baseline. |
| shd_norm | count_mlp | 1 | 20 | 0.0537 | 0.0537 | 0.0537 | 0.0000 | 0.0000 | 0.0210 | Timing-invariant count baseline. |
| shd_norm | count_mlp | 2 | 20 | 0.0537 | 0.0537 | 0.0537 | 0.0000 | 0.0000 | 0.0210 | Timing-invariant count baseline. |
| shd_norm | lif_snn | 0 | 1 | 0.1094 | 0.0781 | 0.0703 | 0.5263 | 0.6579 | 0.0132 | Timing perturbation removes most of the SNN gain. |
| shd_norm | lif_snn | 0 | 5 | 0.0916 | 0.0562 | 0.0635 | 0.8517 | 0.6755 | 0.0229 | Timing perturbation removes most of the SNN gain. |
| shd_norm | lif_snn | 0 | 20 | 0.1563 | 0.0427 | 0.1160 | 1.0684 | 0.3791 | 0.0330 | Timing perturbation removes most of the SNN gain. |
| shd_norm | recurrent_lif_snn | 0 | 1 | 0.0781 | 0.0781 | 0.0781 | 0.0000 | 0.0000 | 0.0209 | Exploratory. |
| shd_norm | recurrent_lif_snn | 0 | 20 | 0.4103 | 0.0684 | 0.0928 | 0.9490 | 0.8812 | 0.0653 | Timing perturbation removes most of the SNN gain. |
| shd_norm | recurrent_lif_snn | 1 | 20 | 0.4493 | 0.0611 | 0.0855 | 0.9723 | 0.9112 | 0.1108 | Timing perturbation removes most of the SNN gain. |
| shd_norm | recurrent_lif_snn | 2 | 20 | 0.4200 | 0.0464 | 0.0647 | 1.0097 | 0.9602 | 0.1789 | Timing perturbation removes most of the SNN gain. |

## Aggregate

| Dataset | Model | Hidden | Epochs | Seeds | Clean | Shuffle | Reverse | TIUS Shuffle | Spike Rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| shd_norm | count_mlp | 128 | 1 | 0 | 0.0469 | 0.0469 | 0.0469 | 0.0000 | 0.0210 |
| shd_norm | count_mlp | 128 | 5 | 0 | 0.0537 | 0.0537 | 0.0537 | 0.0000 | 0.0210 |
| shd_norm | count_mlp | 512 | 20 | 0-2 | 0.0537 +/- 0.0000 | 0.0537 +/- 0.0000 | 0.0537 +/- 0.0000 | 0.0000 +/- 0.0000 | 0.0210 +/- 0.0000 |
| shd_norm | lif_snn | 128 | 1 | 0 | 0.1094 | 0.0781 | 0.0703 | 0.5263 | 0.0132 |
| shd_norm | lif_snn | 128 | 5 | 0 | 0.0916 | 0.0562 | 0.0635 | 0.8517 | 0.0229 |
| shd_norm | lif_snn | 512 | 20 | 0 | 0.1563 | 0.0427 | 0.1160 | 1.0684 | 0.0330 |
| shd_norm | recurrent_lif_snn | 128 | 1 | 0 | 0.0781 | 0.0781 | 0.0781 | 0.0000 | 0.0209 |
| shd_norm | recurrent_lif_snn | 256 | 20 | 0-2 | 0.4265 +/- 0.0203 | 0.0586 +/- 0.0112 | 0.0810 +/- 0.0146 | 0.9770 +/- 0.0306 | 0.1183 +/- 0.0572 |
