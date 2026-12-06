# Draft Spec For Simulation Stepping Primi

<!-- drafted by the CIOS dev queue (job #3058, model tier mid); merged on green CI, reported -->
## Draft spec for simulation stepping primitives in AI lang

This section defines minimal stepping primitives for future STEM simulators inside CIOS version 0.99.0. The primitives operate only on paper or testnet data and never touch mainnet, live wallets, or real keys. They extend the existing kernel sources in kernel/ by adding controlled time advance, state snapshot, and rollback hooks that future simulators can call through the shell and VFS layers.

Primitives are expressed in AI lang with a required fallback chain: cios-model first, then gemini, groq, openrouter, and local only as last resort. Each step records a single hash in kernel/colab_ingest.c style storage and exposes it via procfs for inspection. Stepping respects the t3.micro load guard and never runs alongside local inference.

The design stays additive: new files appear only under docs/queue/ and kernel/ evolve paths. No existing file is overwritten. All operations remain inside the documented 100-450 word limit for any generated artifact and use plain ASCII punctuation. Simulation jobs log outcomes to the scheduler so that success rates for kind test_vectors and milestone markers can be tracked without extra cycles.
