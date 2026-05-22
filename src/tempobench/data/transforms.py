"""Spike tensor transforms used by TempoBench-SNN.

All transforms expect tensors shaped ``[..., time, features]`` or ``[batch, time, features]``
for public helpers below. They preserve binary spikes unless documented otherwise.
"""

from __future__ import annotations

import torch


def time_reverse(spikes: torch.Tensor, time_dim: int = -2) -> torch.Tensor:
    """Reverse spike order along the time dimension."""

    return torch.flip(spikes, dims=(time_dim,))


def rate_preserving_time_shuffle(
    spikes: torch.Tensor,
    time_dim: int = -2,
    generator: torch.Generator | None = None,
) -> torch.Tensor:
    """Shuffle spike times independently for each sample while preserving total counts."""

    moved = spikes.movedim(time_dim, 1).clone()
    if moved.dim() < 3:
        raise ValueError("Expected at least [batch, time, features] after moving time dimension")
    batch, time_steps = moved.shape[0], moved.shape[1]
    flat_tail = moved.shape[2:]
    flattened = moved.reshape(batch, time_steps, -1)
    output = torch.empty_like(flattened)
    for i in range(batch):
        perm = torch.randperm(time_steps, generator=generator, device=spikes.device)
        output[i] = flattened[i, perm]
    return output.reshape(batch, time_steps, *flat_tail).movedim(1, time_dim)


def time_jitter(
    spikes: torch.Tensor,
    max_shift: int,
    time_dim: int = -2,
    generator: torch.Generator | None = None,
) -> torch.Tensor:
    """Jitter each feature's spike train by an integer shift in ``[-max_shift, max_shift]``."""

    if max_shift < 0:
        raise ValueError("max_shift must be non-negative")
    if max_shift == 0:
        return spikes.clone()
    moved = spikes.movedim(time_dim, 1)
    batch, time_steps = moved.shape[0], moved.shape[1]
    flattened = moved.reshape(batch, time_steps, -1)
    output = torch.zeros_like(flattened)
    shifts = torch.randint(
        low=-max_shift,
        high=max_shift + 1,
        size=(batch, flattened.shape[-1]),
        generator=generator,
        device=spikes.device,
    )
    time_index = torch.arange(time_steps, device=spikes.device)
    for i in range(batch):
        for f in range(flattened.shape[-1]):
            shifted = time_index + shifts[i, f]
            valid = (shifted >= 0) & (shifted < time_steps)
            output[i, shifted[valid], f] = torch.maximum(output[i, shifted[valid], f], flattened[i, time_index[valid], f])
    return output.reshape_as(moved).movedim(1, time_dim)


def rate_preserving_circular_time_jitter(
    spikes: torch.Tensor,
    max_shift: int,
    time_dim: int = -2,
    generator: torch.Generator | None = None,
) -> torch.Tensor:
    """Circularly jitter each feature's spike train while preserving counts exactly."""

    if max_shift < 0:
        raise ValueError("max_shift must be non-negative")
    if max_shift == 0:
        return spikes.clone()
    moved = spikes.movedim(time_dim, 1)
    batch, time_steps = moved.shape[0], moved.shape[1]
    flattened = moved.reshape(batch, time_steps, -1)
    shifts = torch.randint(
        low=-max_shift,
        high=max_shift + 1,
        size=(batch, flattened.shape[-1]),
        generator=generator,
        device=spikes.device,
    )
    time_index = torch.arange(time_steps, device=spikes.device).view(1, time_steps, 1)
    source_index = (time_index - shifts.view(batch, 1, -1)) % time_steps
    output = torch.gather(flattened, dim=1, index=source_index)
    return output.reshape_as(moved).movedim(1, time_dim)


def event_drop(
    spikes: torch.Tensor,
    drop_prob: float,
    generator: torch.Generator | None = None,
) -> torch.Tensor:
    """Randomly drop spikes with probability ``drop_prob``."""

    if not 0 <= drop_prob <= 1:
        raise ValueError("drop_prob must be in [0, 1]")
    keep = torch.rand(spikes.shape, generator=generator, device=spikes.device) >= drop_prob
    return spikes * keep.to(spikes.dtype)
