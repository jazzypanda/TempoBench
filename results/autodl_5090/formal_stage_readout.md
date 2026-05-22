# 5090 Formal Stage Readout

Date: 2026-05-19  
Runtime: single NVIDIA RTX 5090, 32GB VRAM  
Status: historical snapshot. For the current 2026-05-20 evidence package, start with `results/README.md` and `results/autodl_5090/story_stress_sprint_20260520/summaries/story_stress_summary.md`.

## Scope

This stage moved the project from V100 gates to formal confirmation without changing the scientific protocol. The 5090 handled the documented h512 Temporal-SHD experiments, the non-recurrent LIF architecture check, and a DVS-Gesture event-vision baseline audit without memory pressure. H800 expansion is not currently justified by hardware need.

## Main Result: Temporal-SHD h512 RecurrentLIFSNN

Use the 30-epoch h512 recurrent result as the formal method table:

- Evidence: `results/autodl_5090/temporal_shd/h512_blockA_30ep/temporal_shd_h512_30ep_method_fulljitter.md`
- Figure: `figures/temporal_shd_h512_30ep_method_fulljitter_5090.svg`

| Method | Clean accuracy | Accuracy AUC | Mean nonzero TIUS | Readout |
|---|---:|---:|---:|---|
| CE | 0.4969 +/- 0.0307 | 0.1677 | 0.4861 | Strong baseline. |
| CE+spike | 0.5039 +/- 0.0043 | 0.1658 | 0.4969 | Strongest clean mean, but not best robustness curve. |
| jitter_aug | 0.4969 +/- 0.0217 | 0.1656 | 0.4808 | Ordinary jitter augmentation is not sufficient. |
| CTC-tiny | 0.4998 +/- 0.0242 | 0.1701 | 0.4640 | Best AUC and lowest mean nonzero TIUS while preserving clean accuracy. |

Interpretation: CTC-tiny gives a modest but protocol-stable robustness-curve improvement. The right claim is not "large accuracy gain"; it is "a lightweight temporal-consistency objective improves the shape of the timing robustness curve after rate shortcuts are controlled."

## Architecture Check: Non-Recurrent LIF

- Evidence: `results/autodl_5090/temporal_shd/lif_h512_blockB_30ep/temporal_shd_lif_h512_30ep_method_fulljitter.md`
- Figure: `figures/temporal_shd_lif_h512_30ep_method_fulljitter_5090.svg`

| Method | Clean accuracy | Accuracy AUC | Mean nonzero TIUS | Readout |
|---|---:|---:|---:|---|
| CE | 0.2011 +/- 0.0067 | 0.0838 | 0.5002 | Weak architecture; appendix-level baseline. |
| CTC-tiny | 0.1933 +/- 0.0058 | 0.0854 | 0.4561 | Same directional robustness signal, with weaker clean accuracy. |

Interpretation: the CTC signal is not purely recurrent-state-specific, but the non-recurrent LIF is too weak to carry the main story.

## Event-Vision Contrast: DVS-Gesture Binary t20/s4

- Evidence: `results/autodl_5090/dvsgesture/binary_t20_s4_baselines_30ep/dvsgesture_binary_baseline_summary.md`
- Figures:
  - `figures/dvsgesture_binary_t20_s4_perturbation_bars_5090.svg`
  - `figures/dvsgesture_binary_t20_s4_baseline_jitter_5090.svg`

| Model | Clean accuracy | Shuffle accuracy | TIUS shuffle | Readout |
|---|---:|---:|---:|---|
| CountMLP | 0.6313 +/- 0.0368 | 0.6313 +/- 0.0368 | 0.0000 +/- 0.0000 | Strong timing-invariant count shortcut. |
| RecurrentLIFSNN | 0.6932 +/- 0.0038 | 0.6679 +/- 0.0022 | 0.0419 +/- 0.0094 | Mild timing contribution above count. |
| TemporalGRU | 0.7386 +/- 0.0328 | 0.6654 +/- 0.0379 | 0.1135 +/- 0.0171 | Dense temporal model finds extra timing signal. |

Interpretation: DVS-Gesture should be used as an event-vision count-shortcut contrast, not as a main CTC demonstration. Running event CTC now would risk turning the paper into an unfocused benchmark sweep.

## Resource Readout

- 5090 completed the current formal blocks without memory pressure.
- Scheduler summaries report zero failed jobs for:
  - h512 recurrent Block A 20ep and 30ep;
  - h512 non-recurrent LIF Block B;
  - DVS-Gesture binary baseline audit.
- Current remote state after sync: GPU idle, no tmux sessions, no active experiment processes.

## Current Paper Implication

The strongest story is now:

1. Classic SHD and DVS-Gesture reveal strong count/rate shortcuts.
2. Temporal-SHD removes the count shortcut and exposes a clean timing-only regime.
3. RecurrentLIFSNN and TemporalGRU learn this timing signal; rate-preserving perturbations destroy it in a dose-response curve.
4. CTC-tiny modestly but consistently improves robustness-curve shape on the controlled timing regime.
5. Hardware expansion to H800 is not needed for the current evidence package.

## Next Work

Do not launch more GPU experiments by default. The next useful work is figure/table consolidation and writing:

- assemble a main figure around SHD vs Temporal-SHD vs DVS-Gesture shortcut contrasts;
- assemble the Temporal-SHD CTC h512 30ep method figure/table;
- keep LIF Block B and DVS-Gesture binary audit as supporting or appendix evidence;
- consider extra datasets only if a concrete paper-figure gap appears.
