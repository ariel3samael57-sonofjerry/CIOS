# Draft Spec For Simulation Timestep Integ

<!-- drafted by the CIOS dev queue (job #14201, model tier large); merged on green CI, reported -->
## Draft spec for simulation timestep integrator in Skynet

The simulation timestep integrator provides a required language stepping primitive for Skynet kernel evolution. All work remains limited to paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live-start commands are permitted at any stage.

Implementation relies on cios-model with the ordered fallback chain of gemini, then groq, then openrouter, then local execution. The integrator must embed real logic directly in the target file. Stubs, comment-only sections, or scaffolding changes are unacceptable. Tests must fail in the absence of the change. Host gate checks and full CI must pass green before merge. Evidence consists of captured test output together with the exact diff that produced the passing state.

The design favors additive updates only. Changes target kernel sources under the freestanding C11 rules already present in the tree. Every element earns inclusion by advancing the stepping primitive without introducing waste or redundant paths. The resulting document records the minimal complete specification that satisfies these constraints while preserving the existing call structure and memory model.
