# Paper Study Of Overnight Vs Intraday Ret

<!-- drafted by the CIOS dev queue (job #6170, model tier large); merged on green CI, reported -->
## Paper study of overnight vs intraday returns on Kraken

This paper-only historical study examines overnight versus intraday returns drawn from Kraken exchange records in simulated conditions. All processing stays inside testnet limits with no mainnet access, live orders, real wallets, or keys involved at any stage. The workflow routes through cios-model using the ordered fallback chain of gemini, then groq, then openrouter, and finally local execution. Actual computation logic for return separation and comparison exists inside the target module. Tests are constructed so they fail without the added logic and pass once the change is present. Host gate checks and full CI runs must both complete green before acceptance. Evidence takes the form of captured test output together with the exact unified diff that produced the result. The study draws on existing paper kraken and paper fitness components already present in the kernel sources while remaining strictly additive.
