# TempoBench-SNN Protocol

目标：用因果反事实和公平能效口径检验 SNN 的 timing utility。

## 1. Benchmark Design Principle

每个实验都必须回答下面至少一个问题：

1. 该模型是否使用了 spike timing，而不只是 spike count？
2. 该 timing utility 是否带来 robustness / OOD / calibration / early-exit 收益？
3. 该收益在 spike rate、latency、bit-width、quantized ANN baseline 公平后是否仍成立？

若一个实验不能回答这些问题之一，就不进入主实验。

## 2. Counterfactual Families

### A. Rate-Preserving Timing-Destroying

保持每个样本、每个通道或局部 bin 的 spike count，破坏时间结构。

- `global_time_shuffle`: 在全样本内随机置换事件时间。
- `channelwise_time_shuffle`: 每个 sensor/channel 独立打乱时间。
- `binwise_count_preserve_shuffle`: 在 coarse bins 内保持 count，打乱 fine timing。
- `time_reverse`: 反转时间顺序；对 speech 是强 timing probe。
- `phase_scramble`: 对 binned spike sequence 做相位扰动，保留功率/计数近似。

### B. Label-Preserving Temporal Corruptions

模拟真实 sensor / event stream degradation。

- `time_jitter(sigma)`: 对 timestamp 加噪。
- `event_drop(p)`: 随机事件丢失。
- `window_drop(width, p)`: 丢弃连续时间窗口。
- `time_warp(alpha)`: 加速/减速。
- `time_skew(k)`: 非线性时间拉伸。
- `event_insert(lambda)`: 插入背景噪声事件。
- `polarity_flip(p)`: 事件视觉可选。

### C. Evidence-Ordering Transforms

检验 early evidence 与 late nuisance 的作用。

- `foreground_first` / `background_first`: 静态图像编码到 spike 时使用。
- `high_activity_first` / `low_activity_first`: 事件数据中按区域/通道活动量排序。
- `early_noise` / `late_noise`: 在不同时间段加入同强度扰动。

### D. Rate-Only / Timing-Only Synthetic Controls

构造可控任务：

- `rate_only`: label 只由 spike count 决定。
- `interval_code`: label 由 inter-spike interval 决定。
- `coincidence_code`: label 由跨通道 coincidence 决定。
- `polychrony_code`: label 由特定 spatio-temporal order 决定。
- `mixed_code`: rate + timing 都有信息。

## 3. Metrics

### Accuracy and Robustness

- Clean accuracy.
- Corrupted accuracy at severity levels `s = 1..5`.
- Mean corruption accuracy, mCA.
- Relative corruption robustness:

```text
RCR = mean_s Acc_corrupt(s) / Acc_clean
```

### Timing Utility

Temporal Information Utility Score:

```text
TIUS = (Acc_original - Acc_rate_preserved_timing_destroyed) / max(Acc_original - Acc_chance, eps)
```

Interpretation:

- `TIUS ~= 0`: model/dataset mostly rate or non-temporal shortcut.
- `TIUS > 0.3`: timing contributes materially.
- `TIUS > 0.6`: task/model strongly timing-dependent.

Also report:

- Count baseline gap: `Acc_model - Acc_count_baseline`.
- Time reversal drop: `Acc_forward - Acc_reversed`.
- Jitter half-life: jitter severity where accuracy loses 50% of clean margin.

### Energy and Latency

Report all, not just one:

- Spike rate per layer and average.
- Time steps / average early-exit step.
- SynOps / AC operations.
- MACs for ANN and first-layer direct/current-coded SNN.
- Bit-width for weights and activations.
- Bit-Time Energy Proxy, BTEP:

```text
BTEP = sum_l [
  N_MAC_l * E_MAC(bit_w, bit_a)
  + N_AC_l * spike_rate_{l-1} * T_eff * E_AC(bit_w)
  + MemoryProxy_l(bit_w, bit_a, spike_rate, T_eff)
]
```

We will not claim BTEP is real hardware energy. It is a controlled proxy for fair comparison.

### Calibration and Early Prediction

- ECE, NLL, Brier score.
- Time-accuracy curve: `Acc(t)`.
- Time-confidence curve: `Conf(t)`.
- Time-calibration curve: `ECE(t)`.
- Early-exit AUC.

## 4. Baseline Groups

### Non-Spiking

- Count-MLP: spike counts per channel/pixel.
- Frame-CNN: binned event frames.
- Quantized Frame-CNN: INT8, optional INT4.
- Small TCN/RNN for speech sequences if needed.

### Spiking

- VGG-SNN / Spike-VGG.
- SEW-ResNet small.
- Spikformer-small or SpikingResformer-Ti in full phase.
- Speech recurrent SNN with LIF.
- LIF + delay layer.
- ALIF/adaptive LIF small variant.

### Training Protocols

- Standard surrogate BPTT.
- Standard event augmentation.
- TET/TAB subset if implementation stable.
- CTC, our proposed protocol.
- Optional: MTT subset for time-step flexibility.

## 5. Causal Temporal Consistency, CTC

CTC has three pieces:

1. **Invariance loss** for label-preserving temporal transforms:

```text
L_inv = KL(p(y|x) || p(y|T_preserve(x)))
```

2. **Timing contrast loss** for rate-preserving label/timing-destroying transforms:

```text
L_con = max(0, m + conf(T_destroy(x), y) - conf(x, y))
```

or supervised CE on destroyed samples when the transformed label is known invalid/chance.

3. **Spike budget penalty**:

```text
L_spike = mean_layer spike_rate_l
```

Total:

```text
L = L_CE + lambda_inv L_inv + lambda_con L_con + lambda_spike L_spike
```

## 6. Reporting Rules

Every main table must include:

- dataset;
- model;
- T;
- params;
- clean accuracy;
- mCA/RCR;
- TIUS;
- spike rate;
- latency / early-exit step;
- BTEP;
- training GPU-hours.

Every main claim must have:

- at least 3 seeds for final version;
- confidence intervals or standard deviation;
- quantized ANN comparison where applicable;
- count-only baseline for timing claims.

## 7. Stop Criteria

Drop an experimental branch if:

- it consumes more than 15 GPU-hours without improving narrative clarity;
- it only improves clean accuracy but not timing/robustness/energy insight;
- it requires large-scale pretraining;
- it cannot be made reproducible with public code/data.

