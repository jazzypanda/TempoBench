"""Dense-cache utilities for event-vision smoke experiments."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np


@dataclass(frozen=True)
class EventDenseSpec:
    root: str | Path
    output: str | Path
    dataset: str = "nmnist"
    time_bins: int = 20
    spatial_downsample: int = 2
    max_train_samples: int | None = 2000
    max_test_samples: int | None = 1000
    seed: int = 0


DATASET_ALIASES = {
    "nmnist": "NMNIST",
    "dvsgesture": "DVSGesture",
}


def events_to_dense_features(
    events: np.ndarray,
    sensor_size: tuple[int, int, int],
    time_bins: int,
    spatial_downsample: int = 1,
) -> np.ndarray:
    """Convert one event sample to ``[features, time]`` spike-count bins."""

    if spatial_downsample < 1:
        raise ValueError("spatial_downsample must be >= 1")
    width, height, channels = sensor_size
    out_w = width // spatial_downsample
    out_h = height // spatial_downsample
    num_features = out_w * out_h * channels
    dense = np.zeros((num_features, time_bins), dtype=np.uint16)
    if len(events) == 0:
        return dense.astype(np.uint8)
    names = events.dtype.names or ()
    required = {"x", "y", "t"}
    if not required.issubset(names):
        raise ValueError(f"Expected event fields {required}, got {names}")
    polarity_field = "p" if "p" in names else None

    x = events["x"].astype(np.int64, copy=False) // spatial_downsample
    y = events["y"].astype(np.int64, copy=False) // spatial_downsample
    p = events[polarity_field].astype(np.int64, copy=False) if polarity_field else np.zeros_like(x)
    t = events["t"].astype(np.float64, copy=False)
    valid = (x >= 0) & (x < out_w) & (y >= 0) & (y < out_h) & (p >= 0) & (p < channels)
    if not np.any(valid):
        return dense.astype(np.uint8)

    x = x[valid]
    y = y[valid]
    p = p[valid]
    t = t[valid]
    t_min = float(t.min())
    t_max = float(t.max())
    if t_max <= t_min:
        bins = np.zeros_like(x)
    else:
        bins = np.floor(((t - t_min) / (t_max - t_min)) * time_bins).astype(np.int64)
        bins = np.clip(bins, 0, time_bins - 1)
    features = (p * out_h + y) * out_w + x
    np.add.at(dense, (features, bins), 1)
    return np.minimum(dense, 255).astype(np.uint8)


def build_event_dense_cache(spec: EventDenseSpec) -> dict[str, int | str | float]:
    import tonic

    dataset_key = spec.dataset.lower()
    if dataset_key not in DATASET_ALIASES:
        raise ValueError(f"Unsupported event dataset: {spec.dataset}")
    dataset_name = DATASET_ALIASES[dataset_key]
    dataset_cls = getattr(tonic.datasets, dataset_name)
    root = Path(spec.root)
    output = Path(spec.output)
    root.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)

    if dataset_key == "nmnist":
        train_set = dataset_cls(save_to=str(root), train=True)
        test_set = dataset_cls(save_to=str(root), train=False)
    elif dataset_key == "dvsgesture":
        train_set = dataset_cls(save_to=str(root), train=True)
        test_set = dataset_cls(save_to=str(root), train=False)
    else:
        raise ValueError(f"Unsupported event dataset: {spec.dataset}")

    sensor_size = tuple(int(v) for v in train_set.sensor_size)
    x_train, y_train = materialize_split(
        train_set,
        sensor_size=sensor_size,
        time_bins=spec.time_bins,
        spatial_downsample=spec.spatial_downsample,
        max_samples=spec.max_train_samples,
        seed=spec.seed,
    )
    x_test, y_test = materialize_split(
        test_set,
        sensor_size=sensor_size,
        time_bins=spec.time_bins,
        spatial_downsample=spec.spatial_downsample,
        max_samples=spec.max_test_samples,
        seed=spec.seed,
    )
    np.savez_compressed(
        output,
        x_train=x_train,
        y_train=y_train,
        x_test=x_test,
        y_test=y_test,
        time_bins=np.array(spec.time_bins, dtype=np.int64),
        spatial_downsample=np.array(spec.spatial_downsample, dtype=np.int64),
        sensor_size=np.array(sensor_size, dtype=np.int64),
    )
    return {
        "dataset": dataset_key,
        "path": str(output),
        "train_size": int(len(y_train)),
        "test_size": int(len(y_test)),
        "num_features": int(x_train.shape[1]),
        "time_bins": int(spec.time_bins),
        "spatial_downsample": int(spec.spatial_downsample),
        "train_spike_rate": float(x_train.mean()),
        "test_spike_rate": float(x_test.mean()),
    }


def materialize_split(
    dataset: Any,
    sensor_size: tuple[int, int, int],
    time_bins: int,
    spatial_downsample: int,
    max_samples: int | None,
    seed: int,
) -> tuple[np.ndarray, np.ndarray]:
    indices = select_indices(dataset, max_samples=max_samples, seed=seed)
    out_w = sensor_size[0] // spatial_downsample
    out_h = sensor_size[1] // spatial_downsample
    num_features = out_w * out_h * sensor_size[2]
    x = np.zeros((len(indices), num_features, time_bins), dtype=np.uint8)
    y = np.zeros((len(indices),), dtype=np.int64)
    for out_idx, dataset_idx in enumerate(indices):
        events, target = dataset[int(dataset_idx)]
        x[out_idx] = events_to_dense_features(
            events,
            sensor_size=sensor_size,
            time_bins=time_bins,
            spatial_downsample=spatial_downsample,
        )
        y[out_idx] = int(target)
    return x, y


def select_indices(dataset: Any, max_samples: int | None, seed: int) -> np.ndarray:
    n = len(dataset)
    if max_samples is None or max_samples >= n:
        return np.arange(n)
    targets = np.asarray(getattr(dataset, "targets", []), dtype=np.int64)
    if targets.shape[0] != n:
        rng = np.random.default_rng(seed)
        return np.sort(rng.choice(n, size=max_samples, replace=False))
    rng = np.random.default_rng(seed)
    classes = sorted(np.unique(targets).tolist())
    per_class = max(1, max_samples // max(1, len(classes)))
    parts = []
    for cls in classes:
        cls_idx = np.flatnonzero(targets == cls)
        rng.shuffle(cls_idx)
        parts.append(cls_idx[:per_class])
    indices = np.concatenate(parts)
    if len(indices) < max_samples:
        remaining = np.setdiff1d(np.arange(n), indices, assume_unique=False)
        rng.shuffle(remaining)
        indices = np.concatenate([indices, remaining[: max_samples - len(indices)]])
    rng.shuffle(indices)
    return indices[:max_samples]
