"""Small baseline models for MVP experiments."""

from __future__ import annotations

import snntorch as snn
import torch
import torch.nn as nn
from snntorch import surrogate


class CountMLP(nn.Module):
    """MLP that only sees spike counts over time."""

    def __init__(self, input_dim: int, hidden_dim: int, num_classes: int) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, num_classes),
        )

    def forward(self, spikes: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        counts = spikes.float().sum(dim=1)
        logits = self.net(counts)
        return logits, spikes.float().mean()


class TemporalGRU(nn.Module):
    """Dense recurrent ANN baseline that sees the full spike sequence."""

    def __init__(self, input_dim: int, hidden_dim: int, num_classes: int) -> None:
        super().__init__()
        self.gru = nn.GRU(input_dim, hidden_dim, batch_first=True)
        self.fc = nn.Linear(hidden_dim, num_classes)

    def forward(self, spikes: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        output, _hidden = self.gru(spikes.float())
        logits = self.fc(output.mean(dim=1))
        dense_activity = torch.ones((), device=spikes.device)
        return logits, dense_activity


class TinyLIFSNN(nn.Module):
    """Tiny LIF SNN for controlled timing experiments.

    The MVP uses membrane readout to avoid making the positive timing controls
    fail only because a tiny hidden layer is too spike-sparse early in training.
    Spike-rate is still reported from the hidden LIF layer.
    """

    def __init__(self, input_dim: int, hidden_dim: int, num_classes: int, beta: float = 0.9) -> None:
        super().__init__()
        self.fc1 = nn.Linear(input_dim, hidden_dim)
        self.lif1 = snn.Leaky(beta=beta, threshold=0.5, spike_grad=surrogate.fast_sigmoid())
        self.fc2 = nn.Linear(hidden_dim, num_classes)

    def forward(self, spikes: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        batch = spikes.shape[0]
        mem1 = torch.zeros(batch, self.fc1.out_features, device=spikes.device)
        logits_sum = torch.zeros(batch, self.fc2.out_features, device=spikes.device)
        spike_rate_sum = torch.zeros((), device=spikes.device)
        for t in range(spikes.shape[1]):
            cur1 = self.fc1(spikes[:, t])
            spk1, mem1 = self.lif1(cur1, mem1)
            logits_sum = logits_sum + self.fc2(mem1)
            spike_rate_sum = spike_rate_sum + spk1.float().mean()
        return logits_sum / spikes.shape[1], spike_rate_sum / spikes.shape[1]


class RecurrentLIFSNN(nn.Module):
    """Small recurrent LIF SNN for temporal-pattern baselines."""

    def __init__(self, input_dim: int, hidden_dim: int, num_classes: int, beta: float = 0.9) -> None:
        super().__init__()
        self.fc_in = nn.Linear(input_dim, hidden_dim)
        self.fc_rec = nn.Linear(hidden_dim, hidden_dim, bias=False)
        self.lif = snn.Leaky(beta=beta, threshold=0.5, spike_grad=surrogate.fast_sigmoid())
        self.fc_out = nn.Linear(hidden_dim, num_classes)

    def forward(self, spikes: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        batch = spikes.shape[0]
        hidden_dim = self.fc_in.out_features
        mem = torch.zeros(batch, hidden_dim, device=spikes.device)
        spk_prev = torch.zeros(batch, hidden_dim, device=spikes.device)
        logits_sum = torch.zeros(batch, self.fc_out.out_features, device=spikes.device)
        spike_rate_sum = torch.zeros((), device=spikes.device)
        for t in range(spikes.shape[1]):
            cur = self.fc_in(spikes[:, t]) + self.fc_rec(spk_prev)
            spk, mem = self.lif(cur, mem)
            logits_sum = logits_sum + self.fc_out(mem)
            spike_rate_sum = spike_rate_sum + spk.float().mean()
            spk_prev = spk
        return logits_sum / spikes.shape[1], spike_rate_sum / spikes.shape[1]
