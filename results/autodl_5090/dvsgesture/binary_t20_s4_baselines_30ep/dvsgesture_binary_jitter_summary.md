# Method Circular-Jitter Sweep

## Method Summary

| Method | Accuracy AUC | Mean nonzero TIUS | n |
|---|---:|---:|---:|
| CountMLP | 0.6313 | 0.0000 | 3 |
| RecurrentLIF | 0.6885 | 0.0094 | 3 |
| TemporalGRU | 0.6901 | 0.0741 | 3 |

## Jitter Levels

| Method | Jitter bins | Accuracy | TIUS | n |
|---|---:|---:|---:|---:|
| CountMLP | 0 | 0.6313 +/- 0.0368 | 0.0000 +/- 0.0000 | 3 |
| CountMLP | 1 | 0.6313 +/- 0.0368 | 0.0000 +/- 0.0000 | 3 |
| CountMLP | 2 | 0.6313 +/- 0.0368 | 0.0000 +/- 0.0000 | 3 |
| CountMLP | 4 | 0.6313 +/- 0.0368 | 0.0000 +/- 0.0000 | 3 |
| CountMLP | 8 | 0.6313 +/- 0.0368 | 0.0000 +/- 0.0000 | 3 |
| RecurrentLIF | 0 | 0.6932 +/- 0.0038 | 0.0000 +/- 0.0000 | 3 |
| RecurrentLIF | 1 | 0.6843 +/- 0.0122 | 0.0146 +/- 0.0253 | 3 |
| RecurrentLIF | 2 | 0.6894 +/- 0.0076 | 0.0062 +/- 0.0188 | 3 |
| RecurrentLIF | 4 | 0.6907 +/- 0.0058 | 0.0042 +/- 0.0096 | 3 |
| RecurrentLIF | 8 | 0.6856 +/- 0.0066 | 0.0126 +/- 0.0126 | 3 |
| TemporalGRU | 0 | 0.7386 +/- 0.0328 | 0.0000 +/- 0.0000 | 3 |
| TemporalGRU | 1 | 0.7058 +/- 0.0358 | 0.0509 +/- 0.0134 | 3 |
| TemporalGRU | 2 | 0.7146 +/- 0.0372 | 0.0373 +/- 0.0084 | 3 |
| TemporalGRU | 4 | 0.6894 +/- 0.0328 | 0.0761 +/- 0.0037 | 3 |
| TemporalGRU | 8 | 0.6528 +/- 0.0194 | 0.1321 +/- 0.0174 | 3 |
