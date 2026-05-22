"""Controlled synthetic spike datasets for rate/timing audits."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import torch
from torch.utils.data import Dataset

SyntheticTask = Literal["rate_only", "interval_code", "coincidence_code", "polychrony_code", "mixed_code"]


@dataclass(frozen=True)
class SyntheticSpec:
    task: SyntheticTask
    num_samples: int = 2048
    time_steps: int = 16
    input_dim: int = 32
    num_classes: int = 4
    noise_rate: float = 0.01
    seed: int = 0


class SyntheticSpikeDataset(Dataset[tuple[torch.Tensor, torch.Tensor]]):
    """Pre-generated synthetic spike dataset.

    Each sample is returned as ``[time, input_dim]`` binary spikes plus an integer label.
    Tasks are intentionally small and controlled:

    - ``rate_only``: label is carried by spike count in a channel group.
    - ``interval_code``: label is carried by the interval between two pulses with matched counts.
    - ``coincidence_code``: label is carried by coincident spikes across channel groups.
    - ``polychrony_code``: label is carried by an ordered spike pattern.
    - ``mixed_code``: combines rate and timing evidence.
    """

    def __init__(self, spec: SyntheticSpec) -> None:
        self.spec = spec
        self.spikes, self.labels = make_synthetic_dataset(spec)

    def __len__(self) -> int:
        return int(self.labels.numel())

    def __getitem__(self, index: int) -> tuple[torch.Tensor, torch.Tensor]:
        return self.spikes[index], self.labels[index]


def make_synthetic_dataset(spec: SyntheticSpec) -> tuple[torch.Tensor, torch.Tensor]:
    generator = torch.Generator().manual_seed(spec.seed)
    labels = torch.randint(spec.num_classes, (spec.num_samples,), generator=generator)
    spikes = (torch.rand(spec.num_samples, spec.time_steps, spec.input_dim, generator=generator) < spec.noise_rate).float()

    if spec.task == "rate_only":
        _apply_rate_only(spikes, labels, spec, generator)
    elif spec.task == "interval_code":
        _apply_interval_code(spikes, labels, spec)
    elif spec.task == "coincidence_code":
        _apply_coincidence_code(spikes, labels, spec)
    elif spec.task == "polychrony_code":
        _apply_polychrony_code(spikes, labels, spec)
    elif spec.task == "mixed_code":
        _apply_rate_only(spikes, labels, spec, generator, strength=0.20)
        _apply_polychrony_code(spikes, labels, spec)
    else:
        raise ValueError(f"Unknown synthetic task: {spec.task}")

    return spikes.clamp_(0, 1), labels.long()


def _class_group(label: int, input_dim: int, num_classes: int) -> slice:
    group = max(1, input_dim // num_classes)
    start = label * group
    end = min(input_dim, start + group)
    return slice(start, end)


def _apply_rate_only(
    spikes: torch.Tensor,
    labels: torch.Tensor,
    spec: SyntheticSpec,
    generator: torch.Generator,
    strength: float = 0.35,
) -> None:
    for cls in range(spec.num_classes):
        mask = labels == cls
        if not bool(mask.any()):
            continue
        group = _class_group(cls, spec.input_dim, spec.num_classes)
        shape = (int(mask.sum()), spec.time_steps, group.stop - group.start)
        spikes[mask, :, group] = (torch.rand(shape, generator=generator) < strength).float()


def _apply_interval_code(spikes: torch.Tensor, labels: torch.Tensor, spec: SyntheticSpec) -> None:
    base_t = max(1, spec.time_steps // 5)
    max_interval = max(1, spec.time_steps - base_t - 2)
    channels = slice(0, max(2, spec.input_dim // 4))
    for idx, cls_tensor in enumerate(labels):
        cls = int(cls_tensor)
        interval = 1 + (cls * max(1, max_interval // spec.num_classes))
        second_t = min(spec.time_steps - 1, base_t + interval)
        spikes[idx, base_t, channels] = 1.0
        spikes[idx, second_t, channels] = 1.0


def _apply_coincidence_code(spikes: torch.Tensor, labels: torch.Tensor, spec: SyntheticSpec) -> None:
    # All classes use the same channels and counts; only coincidence time differs.
    width = max(2, spec.input_dim // 8)
    max_t = max(1, spec.time_steps - 3)
    for idx, cls_tensor in enumerate(labels):
        cls = int(cls_tensor)
        t = 1 + (cls * max(1, max_t // spec.num_classes))
        spikes[idx, t, 0:width] = 1.0
        spikes[idx, t, spec.input_dim // 2 : spec.input_dim // 2 + width] = 1.0


def _apply_polychrony_code(spikes: torch.Tensor, labels: torch.Tensor, spec: SyntheticSpec) -> None:
    # Fixed channels and fixed counts; label is an order over the same channels.
    base_channels = list(range(min(4, spec.input_dim)))
    while len(base_channels) < 4:
        base_channels.append(base_channels[-1])
    orders = [
        base_channels,
        [base_channels[1], base_channels[0], base_channels[3], base_channels[2]],
        list(reversed(base_channels)),
        [base_channels[2], base_channels[3], base_channels[0], base_channels[1]],
    ]
    base_times = torch.linspace(1, spec.time_steps - 2, steps=4).round().long().tolist()
    for idx, cls_tensor in enumerate(labels):
        cls = int(cls_tensor)
        order = orders[cls % len(orders)]
        for t, channel in zip(base_times, order):
            spikes[idx, t, channel] = 1.0
