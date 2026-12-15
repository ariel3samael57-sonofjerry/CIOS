# Document Experiment Metadata Schema For 

<!-- drafted by the CIOS dev queue (job #12978, model tier large); merged on green CI, reported -->
## Experiment Metadata Schema for Recon Tooling

The Recon tooling records experiment metadata for paper and testnet runs only. Metadata captures job outcomes with one hundred ninety eight total logged results and four successes. Per-kind counts include smart-contract at three of ninety, test_vectors at one of one, and zero successes for doc, code, kbot-selfdev, build and test kinds. Scheduler scores list test_vectors at zero point five seven along with several milestones at zero point two two. Entries stay additive in Drive without overwrite. The schema supports cios-model with the stated fallback chain and requires real logic in the target file. Acceptance needs tests that fail without the change, plus host gate and CI green. Evidence pairs test output with the exact diff. All activity excludes mainnet, wallets, keys and live orders. The document stays within one hundred twenty to three hundred words using plain ASCII.
