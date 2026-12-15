# Draft Hdl Gate Netlist Exporter For Seal

<!-- drafted by the CIOS dev queue (job #12038, model tier large); merged on green CI, reported -->
## Draft HDL gate netlist exporter for SEAL EDA tooling

This design document specifies an HDL gate netlist exporter for SEAL EDA tooling restricted to testnet smart contracts. All work remains paper or testnet only with no mainnet activity, wallets, keys or live orders permitted. The exporter integrates cios-model using the ordered fallback chain of gemini then groq then openrouter then local inference. Real functional logic must reside in the target module rather than stubs or comments. Tests are required to fail in the absence of the change while host gate checks and CI remain green. Evidence consists of captured test output together with the exact unified diff that produces the passing state. The implementation follows additive drive rules and applies only after recountable patch validation. Development selects the smallest complete solution that satisfies the acceptance criteria without redundant output or retry cycles.
