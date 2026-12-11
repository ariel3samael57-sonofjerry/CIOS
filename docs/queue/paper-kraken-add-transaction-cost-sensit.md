# Paper Kraken Add Transaction Cost Sensit

<!-- drafted by the CIOS dev queue (job #6057, model tier large); merged on green CI, reported -->
## Paper Kraken: Add transaction cost sensitivity analysis to paper reports

This section describes the addition of transaction cost sensitivity analysis to Paper Kraken paper reports. The change measures how different fee levels alter reported strategy profitability under controlled paper conditions. All work remains limited to paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

The implementation extends existing paper fitness and risk modules to accept configurable fee inputs. Reports now include side-by-side profitability figures for low, medium, and high fee assumptions. Tests verify that profitability rankings shift correctly when fees change. Without the update, tests that check fee impact fail because the prior logic treated fees as fixed.

The update follows the required model fallback order of cios-model, gemini, groq, openrouter, and local. Host gate checks and CI must pass before merge. Evidence consists of passing test output plus the minimal unified diff that introduces the fee parameter handling and report formatting. The approach keeps all modifications additive and confined to paper-only paths.
