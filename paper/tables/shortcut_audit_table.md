# Shortcut Audit Table

| Dataset | Domain | Count Model Clean | Count Model Shuffle | Count TIUS | Temporal Model Clean | Temporal Model Shuffle | Temporal TIUS | Interpretation |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Classic SHD | speech spikes | 0.5392 | 0.5392 | 0.0000 | 0.7666 | 0.3154 | 0.6298 | Strong count shortcut plus temporal signal. |
| Temporal-SHD | speech spikes | 0.0537 | 0.0537 | 0.0000 | 0.4758 | 0.0562 | 0.9857 | Timing-dominant after count shortcut removal. |
| DVS-Gesture binary | event vision | 0.6313 | 0.6313 | 0.0000 | 0.6932 | 0.6679 | 0.0419 | Strong count shortcut with mild timing signal. |

Readout: the benchmark regime changes sharply across datasets. Temporal-SHD is the clean timing-dominant condition; Classic SHD and DVS-Gesture should be used to show why shortcut auditing is necessary.
