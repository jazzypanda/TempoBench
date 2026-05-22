"""Simple hardware-proxy metrics for MVP experiments."""

from __future__ import annotations

import torch


def spike_rate(spikes: torch.Tensor) -> torch.Tensor:
    """Mean spike probability."""

    return spikes.float().mean()


def bit_time_energy_proxy(
    synops: float,
    time_steps: int,
    weight_bits: int = 8,
    activation_bits: int = 1,
    memory_accesses: float = 0.0,
) -> float:
    """Tiny MVP proxy, intentionally conservative and not a hardware energy claim."""

    ac_cost = max(weight_bits, 1) / 8.0
    activation_cost = max(activation_bits, 1) / 8.0
    memory_cost = (weight_bits + activation_bits) / 16.0
    return synops * time_steps * ac_cost * activation_cost + memory_accesses * memory_cost
