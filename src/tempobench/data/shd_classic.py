"""Classic SHD event-to-dense cache utilities."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass(frozen=True)
class SHDDenseSpec:
    root: str | Path = "datasets/raw/shd"
    output: str | Path = "datasets/processed/shd_classic/shd_classic_t100.npz"
    time_bins: int = 100
    num_neurons: int = 700


def events_to_dense(
    events: np.ndarray,
    time_bins: int = 100,
    num_neurons: int = 700,
) -> np.ndarray:
    """Convert one SHD event sample to ``[neurons, time]`` spike-count bins."""

    dense = np.zeros((num_neurons, time_bins), dtype=np.uint16)
    if len(events) == 0:
        return dense.astype(np.uint8)
    names = events.dtype.names or ()
    if "t" not in names:
        raise ValueError(f"Expected event field 't', got {names}")
    if "x" in names:
        neuron_field = "x"
    elif "unit" in names:
        neuron_field = "unit"
    else:
        raise ValueError(f"Expected event field 'x' or 'unit', got {names}")

    times = events["t"].astype(np.float64, copy=False)
    neurons = events[neuron_field].astype(np.int64, copy=False)
    valid = (neurons >= 0) & (neurons < num_neurons)
    if not np.any(valid):
        return dense.astype(np.uint8)
    times = times[valid]
    neurons = neurons[valid]
    t_min = float(times.min())
    t_max = float(times.max())
    if t_max <= t_min:
        bins = np.zeros_like(neurons)
    else:
        normalized = (times - t_min) / (t_max - t_min)
        bins = np.floor(normalized * time_bins).astype(np.int64)
        bins = np.clip(bins, 0, time_bins - 1)
    np.add.at(dense, (neurons, bins), 1)
    return np.minimum(dense, 255).astype(np.uint8)


def build_shd_dense_cache(spec: SHDDenseSpec) -> dict[str, int | str | float]:
    """Download SHD through Tonic if needed and write a compact dense NPZ cache."""

    import tonic

    root = Path(spec.root)
    output = Path(spec.output)
    root.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)

    train_set = tonic.datasets.SHD(save_to=str(root), train=True)
    test_set = tonic.datasets.SHD(save_to=str(root), train=False)
    x_train, y_train = materialize_split(train_set, spec.time_bins, spec.num_neurons)
    x_test, y_test = materialize_split(test_set, spec.time_bins, spec.num_neurons)
    np.savez_compressed(
        output,
        x_train=x_train,
        y_train=y_train,
        x_test=x_test,
        y_test=y_test,
        time_bins=np.array(spec.time_bins, dtype=np.int64),
        num_neurons=np.array(spec.num_neurons, dtype=np.int64),
    )
    return {
        "path": str(output),
        "train_size": int(len(y_train)),
        "test_size": int(len(y_test)),
        "num_neurons": int(spec.num_neurons),
        "time_bins": int(spec.time_bins),
        "train_spike_rate": float(x_train.mean()),
        "test_spike_rate": float(x_test.mean()),
    }


def materialize_split(dataset: object, time_bins: int, num_neurons: int) -> tuple[np.ndarray, np.ndarray]:
    x = np.zeros((len(dataset), num_neurons, time_bins), dtype=np.uint8)
    y = np.zeros((len(dataset),), dtype=np.int64)
    for idx in range(len(dataset)):
        events, target = dataset[idx]  # type: ignore[index]
        x[idx] = events_to_dense(events, time_bins=time_bins, num_neurons=num_neurons)
        y[idx] = int(target)
    return x, y


def load_shd_dense_cache(path: str | Path) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    data = np.load(Path(path))
    return data["x_train"], data["y_train"], data["x_test"], data["y_test"]


def stratified_train_val_indices(y: np.ndarray, val_ratio: float = 0.15, seed: int = 0) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    train_parts = []
    val_parts = []
    for cls in sorted(np.unique(y).tolist()):
        indices = np.flatnonzero(y == cls)
        rng.shuffle(indices)
        val_count = max(1, int(round(len(indices) * val_ratio)))
        val_parts.append(indices[:val_count])
        train_parts.append(indices[val_count:])
    train_idx = np.concatenate(train_parts)
    val_idx = np.concatenate(val_parts)
    rng.shuffle(train_idx)
    rng.shuffle(val_idx)
    return train_idx, val_idx
