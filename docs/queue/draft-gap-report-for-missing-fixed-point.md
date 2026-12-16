# Draft Gap Report For Missing Fixed Point

<!-- drafted by the CIOS dev queue (job #13511, model tier large); merged on green CI, reported -->
## Draft gap report for missing fixed-point trig in SEAL

The CIOS kernel at version 0.99.0 contains fixed-point support in evolve.c for fitness calculations and in skynet_fp.c for equality checks yet lacks trigonometric primitives needed for SEAL operations. Paper simulation runs exposed this gap when regime and momentum modules required sin cos and atan results under integer constraints. The cios-model chain with gemini then groq then openrouter then local confirmed the absence during analysis. Real logic must be added to the target so that tests fail without the change and pass after. Host gate verification plus full CI must stay green. Evidence consists of captured test output and the exact unified diff that applies cleanly. All work remains limited to paper or testnet conditions with no mainnet activity or external keys involved. The report closes the prior simulation finding by documenting the precise shortfall in fixed-point coverage.
