# Document Simulation Timestep Api Contrac

<!-- drafted by the CIOS dev queue (job #13647, model tier large); merged on green CI, reported -->
## Simulation Timestep API Contract for Skynet Research Tooling

This section defines the simulation timestep API contract used by Skynet research tooling in CIOS version 0.99.0. The contract covers paper and testnet environments only. All operations remain offline from live networks and exclude any wallet or key material. The API centers on controlled timestep advancement for fitness evaluation and regime analysis within evolve and related modules.

Core calls accept a fixed-point return series and a minimum training window. Each step returns updated equity, drawdown metrics, and a regime flag. Callers must supply a valid strategy pointer and session count. The implementation rejects incomplete inputs at the host gate. Fallback model selection follows the chain gemini, groq, openrouter, then local cios-model to ensure consistent contract validation.

Acceptance requires executable logic inside the target file, not comments or placeholders. Tests must fail before the change and pass after. Evidence consists of captured test output plus the exact diff that produced the green CI result. The document records only those outcomes that satisfy the t3.micro load guard and the additive Drive rule. All entries stay within the 100-to-450-word limit and use plain ASCII punctuation.
