# Paper Kraken Regime Persistence Length H

<!-- drafted by the CIOS dev queue (job #12378, model tier large); merged on green CI, reported -->
## Paper Kraken: Regime persistence length histogram report

This section documents the paper-only histogram report for regime persistence lengths in the Kraken simulation. The report processes historical paper data to measure how long identified regimes remain stable before transition. All computation stays within testnet boundaries and uses no live feeds, wallets, or order execution. The cios-model runs first with gemini fallback, then groq, openrouter, and local as needed. Output consists of binned counts that feed directly into walk-forward stability checks and paper fitness scoring. The implementation adds real logic to kernel/paper_regime.c and related histogram routines so that tests fail without the change. Host gate verification plus CI green status confirm the addition. Evidence includes captured test output showing correct bin population and the minimal unified diff that introduced the logic. The report supports additive documentation only and avoids any mainnet references or secret material.
