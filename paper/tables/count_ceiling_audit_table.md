# Count-Ceiling Audit Table

Frozen decision rules were registered before launch. The result rows below
exclude pilot neural configurations and choose one count-only ceiling per
dataset by validation accuracy only.

| Dataset/protocol | Chance | Temporal reference | Temporal clean | Count model | Transform | n | Val acc | Test acc | Balanced acc | R_count | Manuscript action |
|---|---:|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| Classic SHD | 0.0500 | RecurrentLIFSNN h512 | 0.7666 | neural/residual_4x1024 | l2 | 8 | 0.8778 +/- 0.0065 | 0.5502 +/- 0.0074 | 0.5453 +/- 0.0074 | 0.698 | shortcut-heavy boundary confirmed |
| DVS-Gesture binary T20/s4 | 0.0909 | RecurrentLIFSNN h512 | 0.6932 | neural/compact_2x1024 | zscore | 8 | 0.7424 +/- 0.0188 | 0.6790 +/- 0.0107 | 0.6790 +/- 0.0107 | 0.976 | shortcut-heavy boundary confirmed |
| SSC | 0.0286 | RecurrentLIFSNN h256/20ep | 0.2459 | neural/compact_2x1024_ln | raw | 8 | 0.0314 +/- 0.0003 | 0.0274 +/- 0.0015 | 0.0286 +/- 0.0000 | -0.005 | green: timing-dominant language allowed |
| Temporal-SHD | 0.0500 | RecurrentLIFSNN h512/30ep | 0.4758 | neural/compact_2x1024_ln | raw | 8 | 0.0598 +/- 0.0021 | 0.0510 +/- 0.0021 | 0.0500 +/- 0.0000 | 0.002 | green: timing-dominant language allowed |
