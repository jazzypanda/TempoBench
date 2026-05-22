"""Temporal-SHD/SSC dense spike dataset utilities."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import h5py
import numpy as np
import torch
from scipy import io
from torch.utils.data import DataLoader, Dataset, Subset

SplitName = Literal["train", "val", "test", "unused", "all"]


TEMPORAL_SPEECH_FILES = {
    "shd_norm": {
        "filename": "shd_norm.mat",
        "url": "https://zenodo.org/record/16153275/files/shd_norm.mat",
        "md5": "e2ee825f4ded786cbaafb2c3c0986125",
        "format": "mat",
    },
    "ssc_norm": {
        "filename": "ssc_norm.h5",
        "url": "https://zenodo.org/record/16153275/files/ssc_norm.h5",
        "md5": "318ea7756c38bcec13122094d510617e",
        "format": "h5",
    },
}


@dataclass(frozen=True)
class TemporalSpeechSpec:
    name: Literal["shd_norm", "ssc_norm"] = "shd_norm"
    root: str | Path = "datasets/raw/temporal-shd"
    split: SplitName = "train"
    train_ratio: float = 0.60
    val_ratio: float = 0.15
    test_ratio: float = 0.15
    time_first: bool = True
    dtype: torch.dtype = torch.float32


class DenseSpikeDataset(Dataset[tuple[torch.Tensor, torch.Tensor]]):
    """Dense spike dataset backed by arrays shaped ``[samples, neurons, time]``."""

    def __init__(self, x: np.ndarray, y: np.ndarray, time_first: bool = True, dtype: torch.dtype = torch.float32) -> None:
        if x.ndim != 3:
            raise ValueError(f"Expected X with shape [samples, neurons, time], got {x.shape}")
        if len(y) != x.shape[0]:
            raise ValueError(f"X/Y length mismatch: {x.shape[0]} vs {len(y)}")
        self.x = x
        self.y = y.astype(np.int64, copy=False).reshape(-1)
        self.time_first = time_first
        self.dtype = dtype

    def __len__(self) -> int:
        return int(self.y.shape[0])

    def __getitem__(self, index: int) -> tuple[torch.Tensor, torch.Tensor]:
        sample = torch.as_tensor(self.x[index], dtype=self.dtype)
        if self.time_first:
            sample = sample.transpose(0, 1).contiguous()
        label = torch.tensor(int(self.y[index]), dtype=torch.long)
        return sample, label


def temporal_speech_path(root: str | Path, name: str) -> Path:
    if name not in TEMPORAL_SPEECH_FILES:
        raise ValueError(f"Unknown temporal speech dataset: {name}")
    return Path(root) / str(TEMPORAL_SPEECH_FILES[name]["filename"])


def load_temporal_speech_arrays(path: str | Path) -> tuple[np.ndarray, np.ndarray]:
    path = Path(path)
    if path.suffix == ".mat":
        data = io.loadmat(path)
        x = data["X"]
        y = data["Y"].reshape(-1)
    elif path.suffix in {".h5", ".hdf5"}:
        with h5py.File(path, "r") as f:
            x = f["X"][:]
            y = f["Y"][:].reshape(-1)
    else:
        raise ValueError(f"Unsupported file extension: {path.suffix}")
    return x.astype(np.float32, copy=False), y.astype(np.int64, copy=False)


def split_indices(
    n: int,
    train_ratio: float = 0.60,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
) -> dict[SplitName, np.ndarray]:
    if min(train_ratio, val_ratio, test_ratio) < 0:
        raise ValueError("Split ratios must be non-negative")
    if train_ratio + val_ratio + test_ratio > 1.0 + 1e-8:
        raise ValueError("Split ratios must sum to <= 1")
    train_end = int(n * train_ratio)
    val_end = int(n * (train_ratio + val_ratio))
    test_end = int(n * (train_ratio + val_ratio + test_ratio))
    all_idx = np.arange(n)
    return {
        "train": all_idx[:train_end],
        "val": all_idx[train_end:val_end],
        "test": all_idx[val_end:test_end],
        "unused": all_idx[test_end:],
        "all": all_idx,
    }


def make_temporal_speech_dataset(spec: TemporalSpeechSpec) -> Dataset[tuple[torch.Tensor, torch.Tensor]]:
    path = temporal_speech_path(spec.root, spec.name)
    x, y = load_temporal_speech_arrays(path)
    dataset = DenseSpikeDataset(x, y, time_first=spec.time_first, dtype=spec.dtype)
    if spec.split == "all":
        return dataset
    indices = split_indices(len(dataset), spec.train_ratio, spec.val_ratio, spec.test_ratio)[spec.split]
    return Subset(dataset, indices.tolist())


def make_temporal_speech_loaders(
    spec: TemporalSpeechSpec,
    batch_size: int = 128,
    num_workers: int = 2,
) -> dict[str, DataLoader]:
    loaders: dict[str, DataLoader] = {}
    for split in ("train", "val", "test"):
        split_spec = TemporalSpeechSpec(
            name=spec.name,
            root=spec.root,
            split=split,  # type: ignore[arg-type]
            train_ratio=spec.train_ratio,
            val_ratio=spec.val_ratio,
            test_ratio=spec.test_ratio,
            time_first=spec.time_first,
            dtype=spec.dtype,
        )
        dataset = make_temporal_speech_dataset(split_spec)
        loaders[split] = DataLoader(
            dataset,
            batch_size=batch_size,
            shuffle=(split == "train"),
            num_workers=num_workers,
            pin_memory=torch.cuda.is_available(),
            drop_last=(split == "train"),
        )
    return loaders
