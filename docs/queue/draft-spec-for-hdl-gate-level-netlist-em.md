# Draft Spec For Hdl Gate Level Netlist Em

<!-- drafted by the CIOS dev queue (job #5955, model tier large); merged on green CI, reported -->
## Draft spec for HDL gate-level netlist emitter in AI lang

This paper-only design adds an emitter that converts AI lang circuit descriptions into gate-level netlists for HDL targets. The emitter runs under cios-model with the fallback chain gemini then groq then openrouter then local. All work stays in testnet or paper environments with no mainnet access, wallets, keys, or live execution.

The emitter produces real logic gates and wires rather than stubs or comments. It emits Verilog or VHDL netlists that pass synthesis checks. Acceptance requires tests that fail before the change and pass after, plus host gate verification and green CI. Evidence consists of test logs and the exact diff that introduced the logic.

Implementation follows additive changes only. The new code lives in kernel/ or an AI lang bootstrap path. Unified diffs must apply cleanly. No files are deleted or overwritten. The emitter avoids any runtime inference on the t3.micro host. All metrics track to existing fitness and regime functions already present in the tree.
