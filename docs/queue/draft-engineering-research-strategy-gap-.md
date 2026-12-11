# Draft Engineering Research Strategy Gap 

<!-- drafted by the CIOS dev queue (job #4415, model tier large); merged on green CI, reported -->
## Draft engineering research strategy gap report template

This template supports filing of missing feature reports for the CIOS kernel version 0.99.0. Kernel sources reside in the kernel directory as freestanding C11 files. Reports identify gaps such as incomplete drivers or missing subsystems while remaining restricted to paper or testnet use. No mainnet activity, real wallets, keys, secrets, or live starts are permitted.

A report opens with a clear feature name drawn from observed kernel files. It states the current status based on line counts and function presence. Next it outlines a minimal research path using the cios-model with the fallback chain of gemini, groq, openrouter, and local. The path stays small, testable on local commits, and additive only.

Each report ends with a dated lesson note that records outcomes without repetition. Reports stay between 120 and 300 words, use plain ASCII punctuation, and contain no code fences. This structure produces focused documents that aid later queue processing and avoid prior error classes such as junk patches or format issues.

<!-- drafted by the CIOS dev queue (job #7417, model tier large); merged on green CI, reported -->
## Draft engineering-research strategy gap closure checklist

This checklist guides closure of gaps in engineering research strategy for CIOS version 0.99.0. All work remains on paper or testnet. No mainnet activity, real wallets, keys, or live orders occur at any stage. Model selection follows the cios-model chain with gemini first, then groq, openrouter, and local fallback only when needed.

A gap closes only when the target file contains real logic that executes correctly. Stubs, comments, or scaffolding changes do not qualify. Tests must fail without the change and pass after it. The host gate must succeed and CI must report green before any merge. Evidence consists of captured test output plus the exact unified diff that produced the result.

Changes stay minimal and additive. Drive files receive new content only. Every step records the failing test first, applies the smallest edit that resolves it, then re-runs the gate. Identical retries are avoided by diagnosing the prior failure. The resulting document stays between 120 and 300 words, uses plain ASCII, and begins with a level-two heading.
