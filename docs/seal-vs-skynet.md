## Decision on SEAL vs Skynet role separation or merge

CIOS 0.99.0 will keep SEAL and Skynet as separate roles. SEAL remains the verification and policy boundary: it checks integrity, signs or validates artifacts, and enforces update and safety rules. Skynet remains the orchestration layer: it schedules work, manages agents, and selects models through cios-model with the fallback chain gemini, then groq, then openrouter, then local. A timeout fails over to the next remote rather than extending one call past the configured cap.

Merging the two would blur trust boundaries and make audit harder. The existing kernel layout already separates orchestration-adjacent code such as kernel/agent.c and kernel/evolve.c from policy and integrity-adjacent code such as kernel/policy.c and kernel/update_sig.c. That separation should be preserved rather than collapsed.

Future integration work should define a narrow request/response interface: Skynet asks SEAL to verify or authorize an action, and SEAL returns a result without sharing mutable runtime state. Tests should cover rejection paths and fallback behavior. All work remains paper or testnet only: no mainnet, no real wallets or keys, no secrets, and no start-live. Changes should stay in Skynet, SEAL, AI lang, or Reptilian where possible, with Python or shell used only for bootstrap.
