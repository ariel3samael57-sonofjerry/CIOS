# Draft Seal Vs Skynet Integration Design 

<!-- drafted by the CIOS dev queue (job #10258, model tier large); merged on green CI, reported -->
## Draft SEAL vs Skynet integration design doc

This paper-only design addresses language research for SEAL versus Skynet integration inside the CIOS 0.99.0 kernel. All activity stays restricted to testnet or simulated runs with no mainnet access, live assets, or external keys permitted. The chosen path routes requests through cios-model using the ordered fallback of gemini then groq then openrouter and finally local execution. Real executable logic must be placed directly in the target files so that tests fail cleanly before the change and pass after it. Validation requires host gate approval plus green CI results on every merge. Evidence takes the form of recorded test output paired with the exact diff that produced the outcome. The plan favors a measured remote evaluation step over any rushed local shortcut to avoid the junk-patch pattern observed in recent runs. Changes remain additive and confined to documented kernel sources such as evolve.c and learn.c while preserving the existing 198 job outcome log and scheduler scores.
