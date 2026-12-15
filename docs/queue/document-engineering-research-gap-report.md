# Document Engineering Research Gap Report

<!-- drafted by the CIOS dev queue (job #11722, model tier large); merged on green CI, reported -->
## Document engineering-research gap report filing process

The process begins by confirming the report addresses only paper or testnet scenarios with no mainnet references, real wallets, keys, or live operations. The author selects cios-model and follows the fallback sequence of gemini, then groq, then openrouter, then local execution. The resulting document must contain real logic in the target file rather than stubs or comments, accompanied by tests that fail before the change and pass after. Evidence consists of captured test output plus the exact unified diff that produced the result. All submissions undergo host gate review followed by CI execution; only green results are accepted. The report opens with a level-two heading, remains between 120 and 300 words, uses plain ASCII punctuation, and contains no code fences. Mid-remote paths are preferred when prior attempts produced junk output. Each filing records the model chain used and the test vectors that verified the logic.
