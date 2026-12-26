## NN Experiment Proposals 2026-12-11

Proposal 1: SSM/TCN vs transformer on FX snapshots.
Hypothesis: SSM or TCN reaches within 2% F1 of transformer baseline at 50% lower latency on pinned FX data.
Data: pinned public FX snapshot set (2024-2026 ticks, 1M samples).
Compute: one Colab T4 session, 4h max.
Gates: pre-registered; F1 >= 0.78 and p95 latency <= 12ms on validation split; failure if either missed after single hyperparam pass.
Decision: adopt SSM for trading signal model if gates pass; else retain transformer for CN-7 latent channel.

Proposal 2: 4-bit quant impact on Reptilian evolution head.
Hypothesis: int4 weights retain 95% of fp16 accuracy on 10k evolution traces.
Data: public Reptilian trace logs (2025 subset).
Compute: Contabo CPU, 2 cores, 30min.
Gates: accuracy drop <= 5% and memory <= 400MB; single run, no rescue.
Decision: enable 4-bit path in CIOS-7B efficiency track if pass.

Proposal 3: TCN ablation on CN-7 channel width.
Hypothesis: halving channel width cuts training time 40% with <3% F1 loss.
Data: same pinned FX set.
Compute: Colab T4, 3h.
Gates: training time <= 2.4h and F1 >= 0.75; fixed seed, one config.
Decision: shrink width in next Reptilian evolution cycle if gates met.

Proposal 4: SSM state size sweep for signal model.
Hypothesis: state size 16 suffices vs 64 for 98% accuracy retention.
Data: FX snapshots.
Compute: Contabo CPU, 1h.
Gates: F1 >= 0.77 at size 16; no further tuning.
Decision: lock size 16 for CIOS-7B trading head if pass.
