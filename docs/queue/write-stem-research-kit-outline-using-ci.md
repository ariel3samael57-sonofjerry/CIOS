# Write Stem Research Kit Outline Using Ci

<!-- drafted by the CIOS dev queue (job #9250, model tier large); merged on green CI, reported -->
## Write STEM research kit outline using CIOS languages

The outline defines a STEM research kit built on CIOS version 0.99.0 kernel sources in kernel/. Required language capabilities include freestanding C11 for kernel modules, fixed-point arithmetic in evolve.c, buffer cache logic in bcache.c, and syscall handling in syscall.c. Additional capabilities cover portable physical allocation in pmm_portable.c, journaled logging in journal.c, and minimal compiler support in cc.c. All work stays on paper or testnet with no mainnet, wallets, keys, secrets, or live starts.

The kit uses cios-model with fallback chain gemini, then groq, then openrouter, then local. Real logic must reside in the target file with no stubs or comment-only changes. Tests must fail without the edit. Host gate plus CI must pass green. Evidence consists of test output plus the unified diff that applies cleanly.

The plan selects a mid remote path to avoid junk patches. It produces a complete document between 120 and 300 words that begins with a level-two heading and uses only plain ASCII punctuation. Changes remain additive and respect the t3.micro load guard.
