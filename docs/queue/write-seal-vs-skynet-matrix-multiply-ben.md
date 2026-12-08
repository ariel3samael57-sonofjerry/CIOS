# Write Seal Vs Skynet Matrix Multiply Ben

<!-- drafted by the CIOS dev queue (job #4096, model tier large); merged on green CI, reported -->
## SEAL vs Skynet Matrix Multiply Benchmark Specification

This section specifies the ENGRES benchmark for matrix multiplication comparison between SEAL and Skynet paths in the CIOS kernel. Research targets the linalg capability gap in slice naming and operation coverage. All activity stays limited to paper and testnet settings with no external network calls or live components.

The benchmark uses cios-model under the ordered fallback of gemini, groq, openrouter, and local execution. Test matrices cover power-of-two dimensions from 32 to 512 to expose scaling behavior and precision limits under freestanding C11 rules. Recorded values include wall time, peak heap allocation from heap.c, and element-wise error against reference results.

Integration points reference existing files such as evolve.c, learn.c, and monte_carlo.c for data generation and scoring. The plan calls for additive documentation only, with changes applied through unified diffs that pass git apply checks. Mid-tier remote model selection takes precedence over local shortcuts to maintain result quality. Word count and format constraints are observed to avoid junk classification.
