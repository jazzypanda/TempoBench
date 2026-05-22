"""Training loop for synthetic MVP tasks."""

from __future__ import annotations

from dataclasses import asdict, dataclass

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, random_split

from tempobench.data.synthetic import SyntheticSpec, SyntheticSpikeDataset
from tempobench.data.transforms import rate_preserving_time_shuffle, time_reverse
from tempobench.metrics.classification import accuracy, expected_calibration_error
from tempobench.metrics.timing import temporal_information_utility_score
from tempobench.models.baselines import CountMLP, TinyLIFSNN


@dataclass(frozen=True)
class SyntheticRunConfig:
    task: str = "interval_code"
    model: str = "lif_snn"
    num_samples: int = 2048
    time_steps: int = 16
    input_dim: int = 32
    hidden_dim: int = 64
    num_classes: int = 4
    noise_rate: float = 0.01
    seed: int = 0
    epochs: int = 5
    batch_size: int = 128
    lr: float = 1e-3


def build_model(config: SyntheticRunConfig) -> nn.Module:
    if config.model == "count_mlp":
        return CountMLP(config.input_dim, config.hidden_dim, config.num_classes)
    if config.model == "lif_snn":
        return TinyLIFSNN(config.input_dim, config.hidden_dim, config.num_classes)
    raise ValueError(f"Unknown model: {config.model}")


def run_synthetic_experiment(config: SyntheticRunConfig, device: torch.device | None = None) -> dict[str, float | str | int]:
    torch.manual_seed(config.seed)
    device = device or torch.device("cuda" if torch.cuda.is_available() else "cpu")
    spec = SyntheticSpec(
        task=config.task,  # type: ignore[arg-type]
        num_samples=config.num_samples,
        time_steps=config.time_steps,
        input_dim=config.input_dim,
        num_classes=config.num_classes,
        noise_rate=config.noise_rate,
        seed=config.seed,
    )
    dataset = SyntheticSpikeDataset(spec)
    train_size = int(0.8 * len(dataset))
    val_size = len(dataset) - train_size
    train_set, val_set = random_split(dataset, [train_size, val_size], generator=torch.Generator().manual_seed(config.seed))
    train_loader = DataLoader(train_set, batch_size=config.batch_size, shuffle=True)
    val_loader = DataLoader(val_set, batch_size=config.batch_size)

    model = build_model(config).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=config.lr)
    criterion = nn.CrossEntropyLoss()
    first_loss = None
    final_loss = None
    for _epoch in range(config.epochs):
        model.train()
        for spikes, labels in train_loader:
            spikes = spikes.to(device)
            labels = labels.to(device)
            logits, _spike_rate = model(spikes)
            loss = criterion(logits, labels)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
            if first_loss is None:
                first_loss = float(loss.detach().cpu())
            final_loss = float(loss.detach().cpu())

    clean = evaluate(model, val_loader, device)
    shuffled = evaluate(model, val_loader, device, transform="shuffle")
    reversed_time = evaluate(model, val_loader, device, transform="reverse")
    chance = 1.0 / config.num_classes
    result: dict[str, float | str | int] = {
        **asdict(config),
        "device": str(device),
        "first_loss": float(first_loss if first_loss is not None else 0.0),
        "final_loss": float(final_loss if final_loss is not None else 0.0),
        "clean_accuracy": clean["accuracy"],
        "clean_ece": clean["ece"],
        "clean_spike_rate": clean["spike_rate"],
        "shuffle_accuracy": shuffled["accuracy"],
        "reverse_accuracy": reversed_time["accuracy"],
        "tius_shuffle": temporal_information_utility_score(clean["accuracy"], shuffled["accuracy"], chance),
        "tius_reverse": temporal_information_utility_score(clean["accuracy"], reversed_time["accuracy"], chance),
    }
    return result


@torch.no_grad()
def evaluate(
    model: nn.Module,
    loader: DataLoader,
    device: torch.device,
    transform: str | None = None,
) -> dict[str, float]:
    model.eval()
    logits_all = []
    labels_all = []
    spike_rates = []
    generator = torch.Generator(device=device).manual_seed(1234)
    for spikes, labels in loader:
        spikes = spikes.to(device)
        labels = labels.to(device)
        if transform == "shuffle":
            spikes = rate_preserving_time_shuffle(spikes, generator=generator)
        elif transform == "reverse":
            spikes = time_reverse(spikes)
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
