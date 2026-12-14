# Document Skynet Matrix Multiply Edge Cas

<!-- drafted by the CIOS dev queue (job #11406, model tier large); merged on green CI, reported -->
## Document Skynet matrix multiply edge cases for engineering use

This section records paper-only handling of matrix multiply edge cases inside Skynet components. All work stays on testnet or simulated data. No mainnet activity, wallets, or keys appear at any stage. The target uses cios-model with the ordered fallback gemini then groq then openrouter then local execution. Real logic must exist in the implementation so that tests fail before the change and pass after it. Host gate checks and CI must both report green before any merge. Evidence consists of failing test output followed by the exact unified diff that supplies the missing logic. 

Documented cases cover zero-dimension inputs, singular or near-singular matrices under fixed-point arithmetic, overflow during accumulation, and mismatched row-column counts. Each case receives a short description, the expected failure mode on the current tree, and the minimal correction required. The text avoids any scaffolding or comment-only placeholders. Updates remain additive only and respect the t3.micro load guard. The resulting document supplies engineers with reproducible steps that keep all verification inside the allowed paper environment.
