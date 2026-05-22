"""Timing utility metrics."""

from __future__ import annotations


def temporal_information_utility_score(
    original_accuracy: float,
    timing_destroyed_accuracy: float,
    chance_accuracy: float,
    eps: float = 1e-8,
) -> float:
    """Normalized accuracy drop after rate-preserving timing destruction."""

    clean_margin = max(original_accuracy - chance_accuracy, eps)
    return (original_accuracy - timing_destroyed_accuracy) / clean_margin
