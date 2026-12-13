# Generate Equity Curve Overlay Report For

<!-- drafted by the CIOS dev queue (job #9220, model tier large); merged on green CI, reported -->
## Generate equity curve overlay report for 15 paper runs

The task produces an automated equity curve overlay report covering fifteen paper runs. All activity stays on paper or testnet. No mainnet access, real wallets, keys, secrets, or live orders occur at any point. The process invokes cios-model through a strict fallback chain of gemini, then groq, then openrouter, then local execution. Real logic must reside inside the target file. Stubs, comment-only changes, or scaffolding are rejected. Tests must fail without the modification and pass after it. Host gate checks plus full CI must both report green. Evidence consists of captured test output together with the exact unified diff that introduced the change. The resulting document begins with a level-two heading, contains only plain ASCII punctuation, and stays between one hundred twenty and three hundred words. Every sentence remains factual and free of code fences.
