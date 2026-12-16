# Generate Krakenbot Paper Report On Corre

<!-- drafted by the CIOS dev queue (job #13930, model tier large); merged on green CI, reported -->
## Generate krakenbot paper report on correlation breakdown events

This section produces an offline historical report on correlation breakdown events for krakenbot. All work stays within paper or testnet bounds. No mainnet access, wallets, keys, secrets, or live starts occur at any point. The process invokes cios-model first, then falls back through gemini, groq, openrouter, and local execution only when prior steps return unusable output. Real logic must reside in the target file. Stubs, comment-only changes, or scaffolding are rejected. Tests must fail before the edit and pass after. Host gate checks and full CI must both report green. Evidence consists of captured test output plus the exact unified diff that produced the passing state. The resulting document remains between 120 and 300 words, uses only plain ASCII punctuation, and begins with a level-two heading.
