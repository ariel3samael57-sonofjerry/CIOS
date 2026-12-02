# Draft Hdl Gate Level Subset Specificatio

<!-- drafted by the CIOS dev queue (job #1563, model tier tiny); merged on green CI, reported -->
## Draft HDL gate-level subset specification for future AI-lang EDA tooling

Research slice naming missing language features for hardware simulation. Paper or testnet only. No mainnet, no real wallets or keys, no secrets, no start-live. Use `cios-model` with fallback chain gemini, then groq, then openrouter, then local. Apply these CIOS development-practice lessons (from knowledge/dev-practices.md). Do not restate them; let them shape the plan and the patch or document:

### Mistakes ledger (2026-12-02 ET)

- **(ledger:junk-patch:2026-12-02)** class `junk-patch` seen 103 time(s) in the last 24h. A usable document must start with a '## ' heading, stay in 100-450 words, use plain ASCII punctuation, and avoid code fences. Prefer a mid remote over a rushed easy/local path when the last reply was junk.
  
- **(ledger:host-gate:2026-12-02)** class `host-gate` seen 3 time(s) in the last 24h. A change is not done until the host gate and tests pass. Fix the failing test before retrying a wider prompt.
  
- **(ledger:timeout:2026-12-02)** class `timeout` seen 280 time(s) in the last 24h. If a backend times out, fail over to the next remote in the chain rather than lengthening a single call past the configured cap.
