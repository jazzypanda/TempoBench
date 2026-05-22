#!/usr/bin/env python
"""Lightweight checks for TempoBench MVP components."""

from __future__ import annotations

import torch

from tempobench.data.synthetic import SyntheticSpec, SyntheticSpikeDataset
from tempobench.data.transforms import (
    event_drop,
    rate_preserving_circular_time_jitter,
    rate_preserving_time_shuffle,
    time_jitter,
    time_reverse,
)
from tempobench.metrics.timing import temporal_information_utility_score


def main() -> int:
    dataset = SyntheticSpikeDataset(SyntheticSpec(task="interval_code", num_samples=32, seed=7))
    spikes = torch.stack([dataset[i][0] for i in range(8)])
    original_count = spikes.sum(dim=1)
    shuffled = rate_preserving_time_shuffle(spikes, generator=torch.Generator().manual_seed(1))
    shuffled_count = shuffled.sum(dim=1)
    assert torch.equal(original_count, shuffled_count), "time shuffle must preserve per-feature counts"
    jittered = rate_preserving_circular_time_jitter(spikes, max_shift=4, generator=torch.Generator().manual_seed(2))
    jittered_count = jittered.sum(dim=1)
    assert torch.equal(original_count, jittered_count), "circular jitter must preserve per-feature counts"
    assert torch.equal(time_reverse(time_reverse(spikes)), spikes), "time reverse should be involutive"
    assert event_drop(spikes, 1.0).sum() == 0, "drop_prob=1 should remove all spikes"
    assert time_jitter(spikes, 0).equal(spikes), "zero jitter should be identity"
    assert temporal_information_utility_score(0.9, 0.5, 0.25) > 0
    print("MVP_UNIT_CHECKS_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
