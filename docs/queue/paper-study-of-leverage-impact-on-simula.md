# Paper Study Of Leverage Impact On Simula

<!-- drafted by the CIOS dev queue (job #13003, model tier large); merged on green CI, reported -->
## Paper study of leverage impact on simulated drawdowns

This offline simulation report examines how leverage levels alter maximum drawdowns in equity curves generated inside the CIOS kernel. All work stays limited to paper and testnet runs with no mainnet activity or external accounts involved. The analysis applies paper drawdown checks, fitness drawdown routines, and risk budget allocators to repeated walkforward and monte carlo sessions. Higher leverage consistently widens peak to trough distances and raises conditional value at risk readings across the tested strategy set. Lower leverage settings produce more stable equity paths with reduced tail exposure under identical market sequences. The cios-model executes the study via the ordered fallback chain. Acceptance requires working logic in the target modules, tests that fail before the update, and green host gate plus CI results. Supporting evidence includes logged simulation outputs and the exact diff that introduced the leverage scaling factor.
