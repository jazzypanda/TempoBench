# Temporal-Resolution Ladder Table

NC-E5 asks whether timing utility is recoverable from coarse temporal
envelopes. Block-count classifiers see no within-block order.

| Dataset | Blocks | n | Chance | Temporal clean | Test acc | Balanced acc | R_block | Interpretation |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| SSC | 2 | 3 | 0.0286 | 0.2459 | 0.0605 +/- 0.0031 | 0.0600 +/- 0.0029 | 0.1470 +/- 0.0141 | too coarse; temporal resolution still needed |
| SSC | 4 | 3 | 0.0286 | 0.2459 | 0.0876 +/- 0.0018 | 0.0881 +/- 0.0007 | 0.2718 +/- 0.0082 | too coarse; temporal resolution still needed |
| SSC | 8 | 3 | 0.0286 | 0.2459 | 0.1454 +/- 0.0056 | 0.1460 +/- 0.0063 | 0.5376 +/- 0.0258 | partial recovery; use temporal-resolution language |
| SSC | 16 | 3 | 0.0286 | 0.2459 | 0.1893 +/- 0.0044 | 0.1889 +/- 0.0039 | 0.7393 +/- 0.0202 | coarse envelope recovers much but not all utility |
| Temporal-SHD | 2 | 3 | 0.0500 | 0.4758 | 0.0716 +/- 0.0125 | 0.0724 +/- 0.0116 | 0.0508 +/- 0.0294 | too coarse; temporal resolution still needed |
| Temporal-SHD | 4 | 3 | 0.0500 | 0.4758 | 0.2702 +/- 0.0133 | 0.2616 +/- 0.0150 | 0.5173 +/- 0.0312 | partial recovery; use temporal-resolution language |
| Temporal-SHD | 8 | 3 | 0.0500 | 0.4758 | 0.4534 +/- 0.0056 | 0.4524 +/- 0.0026 | 0.9474 +/- 0.0131 | coarse envelope nearly sufficient; avoid precise-timing claim |
| Temporal-SHD | 16 | 3 | 0.0500 | 0.4758 | 0.5075 +/- 0.0198 | 0.5048 +/- 0.0174 | 1.0745 +/- 0.0464 | coarse envelope nearly sufficient; avoid precise-timing claim |
