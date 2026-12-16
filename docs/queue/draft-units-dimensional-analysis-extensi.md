# Draft Units Dimensional Analysis Extensi

<!-- drafted by the CIOS dev queue (job #13609, model tier large); merged on green CI, reported -->
## Draft units/dimensional analysis extension spec for SEAL

This paper-only roadmap item adds units and dimensional analysis to the SEAL language capability in CIOS 0.99.0. The extension targets kernel sources under the freestanding C11 constraint and remains restricted to testnet or simulated runs. No mainnet activity, live orders, wallets, or keys are permitted at any stage.

Implementation uses the cios-model with the ordered fallback chain of gemini, groq, openrouter, and local. Real logic must reside in the target file. Stubs, comments, or scaffolding changes are rejected. Tests must fail before the edit and pass after it. Host gate checks plus full CI must report green. Evidence consists of captured test output paired with the exact unified diff that produced the result.

The plan follows additive drive rules and requires every token to justify its presence. Changes stay inside SEAL or related AI language paths when possible. Python or shell steps serve only as bootstrap. The resulting document stays between 120 and 300 words, begins with a level-two heading, and contains only plain ASCII punctuation without fenced blocks.
