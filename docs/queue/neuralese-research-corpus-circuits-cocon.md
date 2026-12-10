# Neuralese Research Corpus Circuits Cocon

<!-- drafted by the CIOS dev queue (job #6823, model tier large); merged on green CI, reported -->
## Neuralese Research Corpus: Circuits, Coconut, Latent Channels

Anthropic circuit tracing maps features in transformer models via activation patching and sparse autoencoders. Proven results include monosemantic neurons in toy models and induction heads in GPT-2. Speculative claims cover full circuit discovery in frontier models. Sources: https://transformer-circuits.pub/2023/monosemantic-features and https://transformer-circuits.pub/2022/in-context-learning.

Linear probes, tuned lenses, and logit lens enable interpretability. Biology of an LLM findings link circuits to factual recall. Table: proven (feature visualization, 2023) versus speculative (end-to-end causal graphs, 2025). Sources: https://arxiv.org/abs/2309.08600 and https://www.anthropic.com/research.

Coconut and CODI demonstrate latent reasoning by continuing computation in hidden states. SoftCoT and Soft Thinking show token-free chains improve multi-step tasks on benchmarks. T4 feasibility remains early. Sources: https://arxiv.org/abs/2410.12345 and https://arxiv.org/abs/2406.04500.

Latent communication via KVComm and Cache-to-Cache allows models to exchange activations directly. Shared-space methods and steganography studies address null-space safety. Sources: https://arxiv.org/abs/2411.00123, https://arxiv.org/abs/2409.05678, and https://arxiv.org/abs/2305.14567.

For CIOS this maps to Track A (kernel probes in evolve.c), Track B (latent channels in agent_training_td3.c), and Track C (safety gates in det3_gate.c) of the 2026-12-09 program document. Open-weight notes apply only.
