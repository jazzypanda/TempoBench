# Temporal-SHD CE vs CTC-light Gate

| Metric | Direction | CE | CTC-light | Delta CTC-CE | n |
|---|---|---:|---:|---:|---:|
| clean_acc | higher | 0.4758 +/- 0.0116 | 0.4432 +/- 0.0192 | -0.0326 | 3 |
| jitter2_acc | higher | 0.4290 +/- 0.0167 | 0.4168 +/- 0.0159 | -0.0122 | 3 |
| shuffle_acc | lower | 0.0562 +/- 0.0073 | 0.0456 +/- 0.0171 | -0.0106 | 3 |
| reverse_acc | lower | 0.0753 +/- 0.0183 | 0.0696 +/- 0.0202 | -0.0057 | 3 |
| tius_jitter2 | lower | 0.1102 +/- 0.0157 | 0.0671 +/- 0.0075 | -0.0431 | 3 |
| tius_shuffle | higher | 0.9857 +/- 0.0168 | 1.0100 +/- 0.0436 | +0.0243 | 3 |
| ece | lower | 0.0499 +/- 0.0101 | 0.0422 +/- 0.0030 | -0.0077 | 3 |
| spike_rate | lower | 0.1150 +/- 0.0728 | 0.1028 +/- 0.0614 | -0.0122 | 3 |

## Gate Readout

- Clean accuracy drop: 0.0326.
- Spike-rate delta: -0.0122.
- ECE delta: -0.0077.
- A useful method track should keep clean accuracy within roughly 0.02-0.03 absolute while improving at least one reliability or efficiency metric.
