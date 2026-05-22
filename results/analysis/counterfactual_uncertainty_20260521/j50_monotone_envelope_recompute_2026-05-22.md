# J50 Monotone-Envelope Recompute

Created: 2026-05-22.

Purpose: close the manuscript gap about whether the reported `J50` values use
the formal monotone-envelope definition.

## Decision

The NC-E4 uncertainty script now computes manuscript `J50` using the
monotone-envelope rule:

\[
\rho^\downarrow(r)=\sup_{s\ge r}\rho(s),
\qquad
J50=\inf\{r:\rho^\downarrow(r)\le 1/2\}.
\]

The previous first-crossing value is retained only as an audit column in
`counterfactual_uncertainty_summary.csv` and
`counterfactual_uncertainty_summary.md`.

## Result

For all four NC-E4 groups, the monotone-envelope `J50` matches the previous
first-crossing `J50` to reported precision. The reason is simple: the relevant
seed-aggregated jitter degradation curves are already monotone on the evaluated
radius grid.

| Group | J50 envelope | Old first-crossing J50 | Manuscript implication |
|---|---:|---:|---|
| Classic SHD / RecurrentLIFSNN | 25.7563 [24.7607, 27.2286] | 25.7563 [24.7607, 27.2286] | no number change |
| Temporal-SHD / RecurrentLIFSNN | 5.9852 [5.5711, 6.5608] | 5.9852 [5.5711, 6.5608] | no number change |
| SSC / RecurrentLIFSNN | 5.4808 [5.3734, 5.6213] | 5.4808 [5.3734, 5.6213] | no number change |
| SSC / TemporalGRU | 3.1688 [3.0602, 3.2773] | 3.1688 [3.0602, 3.2773] | no number change |

## Updated Artifacts

- `scripts/make_counterfactual_uncertainty_summary.py`
- `results/analysis/counterfactual_uncertainty_20260521/counterfactual_uncertainty_summary.csv`
- `results/analysis/counterfactual_uncertainty_20260521/counterfactual_uncertainty_summary.md`
- `figures/asset_freeze/fig06_jitter_uncertainty.{pdf,png,svg}`
- `paper/neurocomputing_manuscript/figures/fig06_jitter_uncertainty.pdf`

No GPU training or model re-evaluation was needed.

