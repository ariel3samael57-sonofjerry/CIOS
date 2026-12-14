# Document Linear Algebra Solver Api Contr

<!-- drafted by the CIOS dev queue (job #11360, model tier large); merged on green CI, reported -->
## Linear Algebra Solver API Contract for Skynet Engineering Apps

The linear algebra solver API contract defines stable interfaces for matrix and vector operations required by Skynet engineering applications. It supports future solver work through explicit function signatures for decomposition, inversion, and system solving while remaining restricted to paper or testnet use. Development follows the cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution. Real logic must appear in the target implementation. Tests must fail in the absence of the change and pass after integration under host gate plus CI verification. Evidence consists of test output together with the exact diff that produced the result. The contract avoids any mainnet activity, real wallets, keys, or live orders. It aligns with existing numerical routines in the kernel sources for fitness evaluation and monte carlo sampling. All changes remain additive and respect load limits on the target hardware.
