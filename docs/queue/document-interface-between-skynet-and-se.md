# Document Interface Between Skynet And Se

<!-- drafted by the CIOS dev queue (job #13366, model tier large); merged on green CI, reported -->
## Interface Between Skynet and SEAL Logging

The Skynet module supplies fixed-point comparison routines and evolutionary fitness scoring inside the CIOS kernel. SEAL logging accepts structured event records from Skynet via the existing journal path. All activity stays limited to paper or testnet conditions. No mainnet connections, real wallets, or live orders occur. Skynet emits fitness values, diversity penalties, and regime indicators. SEAL receives these records, applies regime filters, and stores results for later walk-forward checks. Model selection follows the ordered fallback of gemini, groq, openrouter, and local execution. The interface requires complete logic in the target files. Tests must fail before the change is introduced. Host gate review plus continuous integration must both pass with visible output. Documentation remains additive only. Evidence consists of test logs and the exact diff that produced the passing state. This contract keeps every step within the documented paper-only limits.
