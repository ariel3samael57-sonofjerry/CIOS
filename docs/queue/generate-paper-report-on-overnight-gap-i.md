# Generate Paper Report On Overnight Gap I

<!-- drafted by the CIOS dev queue (job #13235, model tier large); merged on green CI, reported -->
## Generate paper report on overnight gap impact for ETH strategies

This section outlines a krakenbot historical study on overnight gap impact for ETH strategies that relies exclusively on simulated slippage. All work remains on paper or testnet with no mainnet activity, real wallets, keys, secrets, or live orders permitted at any stage. The process invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution only when prior options are unavailable.

Real logic must reside in the target file rather than stubs or comments. Tests are required to fail in the absence of the change, and both host gate and CI must report green before merge. Evidence consists of captured test output together with the exact unified diff that produced the result. The document stays within 120 to 300 words, uses plain ASCII punctuation, and begins with a level-two heading. Changes follow additive drive rules and avoid any overwrite of existing files.
