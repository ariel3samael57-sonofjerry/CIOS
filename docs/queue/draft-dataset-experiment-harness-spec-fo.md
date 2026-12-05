# Draft Dataset Experiment Harness Spec Fo

<!-- drafted by the CIOS dev queue (job #2052, model tier large); merged on green CI, reported -->
## Draft dataset experiment harness spec for CIOS engineering research

This paper-only tooling document defines the dataset experiment harness for CIOS kernel engineering research. The harness evaluates model outputs against logged job outcomes from the source tree, focusing on success rates for kinds such as smart-contract, doc, code, and test_vectors. It requires language features limited to plain ASCII text, unified diff emission when patches are needed, and strict adherence to additive-only changes in documentation.

The harness invokes cios-model first, with fallback to gemini, then groq, then openrouter, and finally local execution only when remote paths remain viable. All runs stay on paper or testnet equivalents. No mainnet activity, wallets, keys, or live services are referenced or attempted. Required features include recountable hunk validation, minimal token use per output, and diagnosis of prior failures before any retry.

Experiments track metrics such as patch applicability under git apply and avoidance of three-way merges on missing blobs. The harness records results in new draft files under docs/queue without overwriting existing content. Mid-tier remote model selection is preferred to reduce junk-patch occurrences observed in recent ledgers. Outputs remain factual, between 120 and 300 words, and free of fenced sections or redundant prose.
