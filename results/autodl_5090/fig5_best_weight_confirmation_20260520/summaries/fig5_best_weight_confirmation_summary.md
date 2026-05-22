# Fig. 5 Best-Weight Confirmation Summary

This summary combines the original story-stress seeds `0-2` with the Fig. 5 confirmation seeds `3-7` for `combined_cw0p05_ce0p002`.

| Condition | n | Seeds | Clean | AUC | Mean nonzero TIUS | Spike rate | ECE |
|---|---:|---|---:|---:|---:|---:|---:|
| combined_cw0p05_ce0p002_8seed | 8 | 0,1,2,3,4,5,6,7 | 0.4936 +/- 0.0258 | 0.1762 +/- 0.0136 | 0.4505 | 0.2274 | 0.0542 |
| CE_8seed | 8 | 0,1,2,3,4,5,6,7 | 0.4910 +/- 0.0295 | 0.1667 +/- 0.0138 | 0.4807 | 0.2103 | 0.0536 |
| jitter_aug_8seed | 8 | 0,1,2,3,4,5,6,7 | 0.4837 +/- 0.0320 | 0.1652 +/- 0.0110 | 0.4713 | 0.2322 | 0.0631 |
| CTC_no_counter_8seed | 8 | 0,1,2,3,4,5,6,7 | 0.4951 +/- 0.0164 | 0.1755 +/- 0.0099 | 0.4577 | 0.2501 | 0.0459 |

## Delta Readout

- combined 8-seed AUC minus CE 8-seed AUC: `+0.0094`
- combined 8-seed AUC minus jitter_aug 8-seed AUC: `+0.0110`
- combined 8-seed AUC minus CTC_no_counter 8-seed AUC: `+0.0006`

Interpretation rule: promote the combined weight only as a stronger mechanism lead if the eight-seed AUC remains clearly above CE/jitter_aug and competitive with or above CTC_no_counter. Otherwise, keep Fig. 5 as a claim-sieve.
