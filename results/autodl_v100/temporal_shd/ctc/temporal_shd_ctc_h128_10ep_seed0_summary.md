# Temporal-SHD CTC h128 10ep seed0

| Run | Method | Clean | Jitter | Shuffle | Reverse | TIUS jitter | TIUS shuffle | ECE | Spike rate | Weights |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| temporal_shd_ce_reclif_h128_10ep_seed0 | ce | 0.2979 | 0.2784 | 0.0427 | 0.0940 | 0.0788 | 1.0293 | 0.0340 | 0.0840 | c=0.5, e=0.05, s=0.001 |
| temporal_shd_ctc_light_reclif_h128_10ep_seed0 | ctc | 0.2930 | 0.2784 | 0.0464 | 0.0842 | 0.0603 | 1.0148 | 0.0422 | 0.0746 | c=0.1, e=0.01, s=0.0005 |
| temporal_shd_ctc_reclif_h128_10ep_seed0 | ctc | 0.2637 | 0.2625 | 0.0562 | 0.0977 | 0.0057 | 0.9712 | 0.0370 | 0.0680 | c=0.5, e=0.05, s=0.001 |
| temporal_shd_jitter_aug_reclif_h128_10ep_seed0 | jitter_aug | 0.2466 | 0.2466 | 0.0440 | 0.0818 | 0.0000 | 1.0307 | 0.0568 | 0.0666 | c=0.5, e=0.05, s=0.001 |
