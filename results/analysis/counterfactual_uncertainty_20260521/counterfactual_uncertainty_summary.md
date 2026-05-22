# NC-E4 Counterfactual Uncertainty Summary

Bootstrap resamples seed-level runs with replacement. The J50 value is the
interpolated jitter radius at which the conservative monotone envelope of
the normalized clean-over-chance margin reaches one half. The comparison
column records the old first-crossing value; `max+1` means the observed
curve did not cross within tested radii.

| Group | n | Clean | Shuffle | TIUS shuffle | Jitter AUC | J50 envelope | Old first-crossing J50 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Classic SHD / RecurrentLIFSNN | 3 | 0.7666 [0.7367, 0.7946] | 0.3154 [0.2995, 0.3388] | 0.6298 [0.6122, 0.6528] | 0.5440 [0.5322, 0.5592] | 25.7563 [24.7607, 27.2286] | 25.7563 [24.7607, 27.2286] |
| Temporal-SHD / RecurrentLIFSNN | 3 | 0.4758 [0.4640, 0.4872] | 0.0562 [0.0488, 0.0635] | 0.9857 [0.9691, 1.0027] | 0.1551 [0.1409, 0.1739] | 5.9852 [5.5711, 6.5608] | 5.9852 [5.5711, 6.5608] |
| SSC / RecurrentLIFSNN | 3 | 0.2459 [0.2357, 0.2652] | 0.0303 [0.0282, 0.0327] | 0.9918 [0.9802, 1.0015] | 0.0766 [0.0757, 0.0774] | 5.4808 [5.3734, 5.6213] | 5.4808 [5.3734, 5.6213] |
| SSC / TemporalGRU | 3 | 0.4302 [0.4237, 0.4346] | 0.0295 [0.0276, 0.0328] | 0.9977 [0.9894, 1.0026] | 0.0925 [0.0911, 0.0951] | 3.1688 [3.0602, 3.2773] | 3.1688 [3.0602, 3.2773] |
