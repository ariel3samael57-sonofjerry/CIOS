# Draft Spec For Ode Integrator Module In 

<!-- drafted by the CIOS dev queue (job #15493, model tier large); merged on green CI, reported -->
## Draft spec for ODE integrator module in Skynet simulation capability design

The ODE integrator module extends Skynet simulation for differential equation solving in paper-only fitness evaluation. It targets kernel/evolve.c and related fitness files to add real numerical integration logic. The design uses cios-model with fallback to gemini, groq, openrouter, then local execution. All work stays in testnet or paper environments with no mainnet access, wallets, keys, or live orders permitted.

Acceptance requires functional code in the target files rather than stubs or comments. Tests must fail before the change and pass after. Host gate checks and CI must report green status. Evidence consists of captured test output plus the exact unified diff that produced the result. Changes follow additive drive rules and unified diff format that applies cleanly via git apply. The module supports fixed-point arithmetic to match existing kernel constraints in freestanding C11.
