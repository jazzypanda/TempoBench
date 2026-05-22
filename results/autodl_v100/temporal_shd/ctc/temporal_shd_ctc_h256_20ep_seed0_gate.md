# Temporal-SHD CE vs CTC-light Gate

| Metric | Direction | CE | CTC-light | Delta CTC-CE | n |
|---|---|---:|---:|---:|---:|
| clean_acc | higher | 0.4640 +/- 0.0000 | 0.4396 +/- 0.0000 | -0.0244 | 1 |
| jitter2_acc | higher | 0.4139 +/- 0.0000 | 0.4115 +/- 0.0000 | -0.0024 | 1 |
| shuffle_acc | lower | 0.0562 +/- 0.0000 | 0.0403 +/- 0.0000 | -0.0159 | 1 |
| reverse_acc | lower | 0.0806 +/- 0.0000 | 0.0794 +/- 0.0000 | -0.0012 | 1 |
| tius_jitter2 | lower | 0.1209 +/- 0.0000 | 0.0721 +/- 0.0000 | -0.0488 | 1 |
| tius_shuffle | higher | 0.9851 +/- 0.0000 | 1.0249 +/- 0.0000 | +0.0398 | 1 |
| ece | lower | 0.0442 +/- 0.0000 | 0.0396 +/- 0.0000 | -0.0046 | 1 |
| spike_rate | lower | 0.0686 +/- 0.0000 | 0.0643 +/- 0.0000 | -0.0042 | 1 |

## Gate Readout

- Clean accuracy drop: 0.0244.
- Spike-rate delta: -0.0042.
- ECE delta: -0.0046.
- A useful method track should keep clean accuracy within roughly 0.02-0.03 absolute while improving at least one reliability or efficiency metric.
