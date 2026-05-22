"""Training loop for dense Temporal-SHD/SSC MVP experiments."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path

import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from tempobench.data.temporal_speech import DenseSpikeDataset, load_temporal_speech_arrays, split_indices
from tempobench.data.transforms import rate_preserving_circular_time_jitter, rate_preserving_time_shuffle, time_reverse
from tempobench.metrics.classification import accuracy, expected_calibration_error
from tempobench.metrics.timing import temporal_information_utility_score
from tempobench.models.baselines import CountMLP, RecurrentLIFSNN, TemporalGRU, TinyLIFSNN


@dataclass(frozen=True)
class TemporalSpeechRunConfig:
    dataset_name: str = "shd_norm"
    data_path: str = "datasets/raw/temporal-shd/shd_norm.mat"
    model: str = "count_mlp"
    hidden_dim: int = 128
    epochs: int = 5
    batch_size: int = 128
    lr: float = 1e-3
    seed: int = 0
    train_ratio: float = 0.60
    val_ratio: float = 0.15
    test_ratio: float = 0.15
    num_workers: int = 2
    max_train_batches: int | None = None
    max_eval_batches: int | None = None
    select_best_val: bool = False
    jitter_bins: tuple[int, ...] = ()


def build_model(model_name: str, input_dim: int, hidden_dim: int, num_classes: int) -> nn.Module:
    if model_name == "count_mlp":
        return CountMLP(input_dim, hidden_dim, num_classes)
    if model_name == "temporal_gru":
        return TemporalGRU(input_dim, hidden_dim, num_classes)
    if model_name == "lif_snn":
        return TinyLIFSNN(input_dim, hidden_dim, num_classes)
    if model_name == "recurrent_lif_snn":
        return RecurrentLIFSNN(input_dim, hidden_dim, num_classes)
    raise ValueError(f"Unknown model: {model_name}")


def run_temporal_speech_experiment(
    config: TemporalSpeechRunConfig,
    device: torch.device | None = None,
) -> dict[str, float | int | str]:
    torch.manual_seed(config.seed)
    device = device or torch.device("cuda" if torch.cuda.is_available() else "cpu")
    x, y = load_temporal_speech_arrays(config.data_path)
    n, num_neurons, time_steps = x.shape
    num_classes = int(y.max()) + 1
    splits = split_indices(n, config.train_ratio, config.val_ratio, config.test_ratio)

    train_set = DenseSpikeDataset(x[splits["train"]], y[splits["train"]], time_first=True)
    val_set = DenseSpikeDataset(x[splits["val"]], y[splits["val"]], time_first=True)
    test_set = DenseSpikeDataset(x[splits["test"]], y[splits["test"]], time_first=True)
    train_loader = DataLoader(
        train_set,
        batch_size=config.batch_size,
        shuffle=True,
        num_workers=config.num_workers,
        pin_memory=torch.cuda.is_available(),
        drop_last=True,
    )
    val_loader = DataLoader(val_set, batch_size=config.batch_size, shuffle=False, num_workers=config.num_workers)
    test_loader = DataLoader(test_set, batch_size=config.batch_size, shuffle=False, num_workers=config.num_workers)

    model = build_model(config.model, num_neurons, config.hidden_dim, num_classes).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=config.lr)
    criterion = nn.CrossEntropyLoss()
    first_loss = None
    final_loss = None
    best_epoch = -1
    best_val_accuracy = -1.0
    best_state: dict[str, torch.Tensor] | None = None
    val_history: list[dict[str, float | int]] = []
    for epoch in range(config.epochs):
        model.train()
        for batch_idx, (spikes, labels) in enumerate(train_loader):
            if config.max_train_batches is not None and batch_idx >= config.max_train_batches:
                break
            spikes = spikes.to(device, non_blocking=True)
            labels = labels.to(device, non_blocking=True)
            logits, _rate = model(spikes)
            loss = criterion(logits, labels)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
            if first_loss is None:
                first_loss = float(loss.detach().cpu())
            final_loss = float(loss.detach().cpu())
        if config.select_best_val:
            epoch_val = evaluate(model, val_loader, device, max_batches=config.max_eval_batches)
            val_history.append(
                {
                    "epoch": int(epoch),
                    "accuracy": float(epoch_val["accuracy"]),
                    "ece": float(epoch_val["ece"]),
                    "spike_rate": float(epoch_val["spike_rate"]),
                }
            )
            if epoch_val["accuracy"] > best_val_accuracy:
                best_val_accuracy = epoch_val["accuracy"]
                best_epoch = epoch
                best_state = {key: value.detach().cpu().clone() for key, value in model.state_dict().items()}

    if best_state is not None:
        model.load_state_dict(best_state)
        model.to(device)

    val_clean = evaluate(model, val_loader, device, max_batches=config.max_eval_batches)
    test_clean = evaluate(model, test_loader, device, max_batches=config.max_eval_batches)
    test_shuffle = evaluate(model, test_loader, device, transform="shuffle", max_batches=config.max_eval_batches)
    test_reverse = evaluate(model, test_loader, device, transform="reverse", max_batches=config.max_eval_batches)
    chance = 1.0 / num_classes
    jitter_results = {}
    for jitter in config.jitter_bins:
        jitter_eval = evaluate(model, test_loader, device, transform=f"circular_jitter:{jitter}", max_batches=config.max_eval_batches)
        jitter_results[f"test_circular_jitter_{jitter}_accuracy"] = jitter_eval["accuracy"]
        jitter_results[f"tius_circular_jitter_{jitter}"] = temporal_information_utility_score(
            test_clean["accuracy"], jitter_eval["accuracy"], chance
        )
    result: dict[str, float | int | str] = {
        **asdict(config),
        "data_path": str(Path(config.data_path)),
        "device": str(device),
        "num_samples": int(n),
        "num_neurons": int(num_neurons),
        "time_steps": int(time_steps),
        "num_classes": int(num_classes),
        "train_size": int(len(train_set)),
        "val_size": int(len(val_set)),
        "test_size": int(len(test_set)),
        "unused_size": int(len(splits["unused"])),
        "first_loss": float(first_loss if first_loss is not None else 0.0),
        "final_loss": float(final_loss if final_loss is not None else 0.0),
        "best_epoch": int(best_epoch),
        "best_val_accuracy": float(best_val_accuracy),
        "val_history": val_history,
        "val_accuracy": val_clean["accuracy"],
        "val_ece": val_clean["ece"],
        "test_accuracy": test_clean["accuracy"],
        "test_ece": test_clean["ece"],
        "test_spike_rate": test_clean["spike_rate"],
        "test_shuffle_accuracy": test_shuffle["accuracy"],
        "test_reverse_accuracy": test_reverse["accuracy"],
        "tius_shuffle": temporal_information_utility_score(test_clean["accuracy"], test_shuffle["accuracy"], chance),
        "tius_reverse": temporal_information_utility_score(test_clean["accuracy"], test_reverse["accuracy"], chance),
        **jitter_results,
    }
    return result


@torch.no_grad()
def evaluate(
    model: nn.Module,
    loader: DataLoader,
    device: torch.device,
    transform: str | None = None,
    max_batches: int | None = None,
) -> dict[str, float]:
    model.eval()
    logits_all = []
    labels_all = []
    spike_rates = []
    generator = torch.Generator(device=device).manual_seed(12345)
    for batch_idx, (spikes, labels) in enumerate(loader):
        if max_batches is not None and batch_idx >= max_batches:
            break
        spikes = spikes.to(device, non_blocking=True)
        labels = labels.to(device, non_blocking=True)
        if transform == "shuffle":
            spikes = rate_preserving_time_shuffle(spikes, generator=generator)
        elif transform == "reverse":
            spikes = time_reverse(spikes)
        elif transform and transform.startswith("circular_jitter:"):
            max_shift = int(transform.split(":", maxsplit=1)[1])
            spikes = rate_preserving_circular_time_jitter(spikes, max_shift=max_shift, generator=generator)
        logits, rate = model(spikes)
        logits_all.append(logits)
        labels_all.append(labels)
        spike_rates.append(rate.detach())
    logits_cat = torch.cat(logits_all)
    labels_cat = torch.cat(labels_all)
    return {
        "accuracy": float(accuracy(logits_cat, labels_cat).cpu()),
        "ece": float(expected_calibration_error(logits_cat, labels_cat).cpu()),
        "spike_rate": float(torch.stack(spike_rates).mean().cpu()),
    }
