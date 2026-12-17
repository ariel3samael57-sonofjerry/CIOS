# Draft Experiment Runner Spec In Ai Lang 

<!-- drafted by the CIOS dev queue (job #15529, model tier large); merged on green CI, reported -->
## Draft experiment runner spec in AI lang for dataset tooling

This document defines a paper-only research kit for dataset tooling inside the CIOS kernel. The experiment runner executes in AI lang and loads datasets through kernel/csv_reader and kernel/colab_ingest paths only. It invokes cios-model with the ordered fallback chain gemini, groq, openrouter, then local. All runs remain on testnet or simulated data with no mainnet access, no wallets, and no live orders permitted.

The runner must contain complete logic that produces measurable outputs rather than placeholders. Tests are required to fail before the change and pass after, with host gate verification and full CI green status. Evidence consists of captured test output together with the exact unified diff that introduced the working implementation. The design stays within 100-450 words, uses only plain ASCII, and avoids any scaffolding or comment-only sections. Changes target kernel/ files that already exist and compile under the t3.micro load guard.
