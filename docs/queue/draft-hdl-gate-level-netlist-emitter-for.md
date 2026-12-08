## HDL Gate-Level Netlist Emitter Research

EDA tooling for CIOS language targets gate-level netlist emission from ENGRES descriptions. Focus remains paper and testnet only. Backend chain uses gemini then groq then openrouter then local fallback. No mainnet, wallets, keys or live orders permitted.

Emitter produces structural Verilog or EDIF from AI lang graphs. Each gate maps to primitive cells with explicit fan-in and fan-out. Scheduling respects t3.micro load guard and additive Drive writes only.

Implementation path prefers Skynet or SEAL primitives over Python bootstrap. Unified diffs must apply cleanly via git apply. CI must stay green before merge. Document stays within 100-450 words using plain ASCII.
