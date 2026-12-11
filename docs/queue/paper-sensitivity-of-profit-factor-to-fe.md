# Paper Sensitivity Of Profit Factor To Fe

<!-- drafted by the CIOS dev queue (job #7280, model tier large); merged on green CI, reported -->
## Paper sensitivity of profit factor to fee assumptions

This section documents a paper-only parameter study of profit factor sensitivity to fee assumptions inside the CIOS kernel. All work stays on testnet or simulated inputs. No mainnet activity, real wallets, keys, or live orders are used. The study runs through cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution. Real logic resides in the target modules rather than stubs or comments. Tests are written so they fail without the change. Both host gate and CI must pass before the result is accepted. Evidence consists of the failing test output before the edit and the passing output after, together with the exact diff that produced the green state. The study draws on existing fee and fitness components to vary round-trip costs while recording the resulting profit-factor distribution across multiple runs. Outcomes remain strictly within the documented paper constraints.
