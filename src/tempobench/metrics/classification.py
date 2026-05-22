"""Classification metrics."""

from __future__ import annotations

import torch


def accuracy(logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
    """Top-1 accuracy as a scalar tensor."""

    return (logits.argmax(dim=-1) == targets).float().mean()


def expected_calibration_error(logits: torch.Tensor, targets: torch.Tensor, num_bins: int = 15) -> torch.Tensor:
    """Expected calibration error for multiclass logits."""

    probs = logits.softmax(dim=-1)
    confidences, predictions = probs.max(dim=-1)
    correct = predictions.eq(targets)
    ece = torch.zeros((), device=logits.device)
    bin_boundaries = torch.linspace(0, 1, num_bins + 1, device=logits.device)
    for lower, upper in zip(bin_boundaries[:-1], bin_boundaries[1:]):
        in_bin = confidences.gt(lower) & confidences.le(upper)
        if in_bin.any():
            prop = in_bin.float().mean()
            acc = correct[in_bin].float().mean()
            conf = confidences[in_bin].mean()
            ece = ece + torch.abs(conf - acc) * prop
    return ece
