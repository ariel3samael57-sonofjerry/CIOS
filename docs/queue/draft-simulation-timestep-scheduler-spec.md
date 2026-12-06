# Draft Simulation Timestep Scheduler Spec

<!-- drafted by the CIOS dev queue (job #2444, model tier mid); merged on green CI, reported -->
## Draft simulation timestep scheduler spec for Skynet kernel

The simulation timestep scheduler provides controlled advancement for engineering models inside the Skynet kernel. It operates exclusively on paper or testnet configurations and rejects any mainnet access, live orders, or external wallet interaction. All state remains in kernel memory and follows additive-only updates to existing structures.

Model selection uses a fixed fallback chain. The primary path calls cios-model. Failures proceed in order to gemini, groq, openrouter, and a local instance. Each call supplies only the minimal context required for the current timestep decision. No secrets or keys are ever passed to these endpoints.

Timestep logic validates constraints before each increment. Registered tasks receive a single discrete step, after which results feed into observe and evolve modules for fitness recording. The scheduler records outcomes without overwriting prior data. Resource limits follow the documented t3.micro guard and avoid concurrent inference loads.

Interfaces expose registration, status query, and step execution calls. Error paths terminate through the kernel panic handler. The design favors the smallest complete implementation that satisfies the engineering stepping requirement while remaining compatible with the listed kernel sources.
