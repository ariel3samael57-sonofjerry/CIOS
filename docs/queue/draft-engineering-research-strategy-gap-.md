# Draft Engineering Research Strategy Gap 

<!-- drafted by the CIOS dev queue (job #4415, model tier large); merged on green CI, reported -->
## Draft engineering research strategy gap report template

This template supports filing of missing feature reports for the CIOS kernel version 0.99.0. Kernel sources reside in the kernel directory as freestanding C11 files. Reports identify gaps such as incomplete drivers or missing subsystems while remaining restricted to paper or testnet use. No mainnet activity, real wallets, keys, secrets, or live starts are permitted.

A report opens with a clear feature name drawn from observed kernel files. It states the current status based on line counts and function presence. Next it outlines a minimal research path using the cios-model with the fallback chain of gemini, groq, openrouter, and local. The path stays small, testable on local commits, and additive only.

Each report ends with a dated lesson note that records outcomes without repetition. Reports stay between 120 and 300 words, use plain ASCII punctuation, and contain no code fences. This structure produces focused documents that aid later queue processing and avoid prior error classes such as junk patches or format issues.
