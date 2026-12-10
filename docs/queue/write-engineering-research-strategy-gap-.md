# Write Engineering Research Strategy Gap 

<!-- drafted by the CIOS dev queue (job #5799, model tier large); merged on green CI, reported -->
## Engineering Research Strategy Gap Report Template

This template standardizes the app feedback loop for CIOS engineering research. It restricts all activity to paper or testnet environments and excludes any mainnet, wallet, or live operations. The process begins with the cios-model and applies the fallback sequence of gemini, groq, openrouter, and local execution when needed. Each report opens with a clear heading, remains between 120 and 300 words, and uses only plain ASCII punctuation without code fences. 

The template requires identification of strategy gaps through measured outcomes from prior jobs. It records success rates by kind and milestone, then proposes targeted adjustments that favor additive changes and verified CI results. Reports must prefer mid-tier remote paths over immediate local execution after any prior junk output. Timeout conditions trigger immediate failover to the next model in the chain. Final sections list concrete next steps limited to kernel sources in the documented tree, ensuring every element earns its place through direct relevance to observed metrics.
