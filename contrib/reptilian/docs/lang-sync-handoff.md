# Lang Sync Handoff

<!-- drafted by the CIOS dev queue (job #359, model tier large); merged on green CI, reported -->
## [SC W26][tiny-ok] Reptilian: hand off docs/examples to lang-sync for GitHub + additive Drive copy

Reptilian 1.6.2 import was approved by Adam on 2026-12-01. All work stays inside contrib/reptilian and covers the 22 crates at that version. Documentation and examples move through the single existing lang-sync path only. No second sync route is created. Drive receives the files as an additive copy with no overwrites or deletions.

The handoff plan requires every file to pass the current CI checks before any merge. Test vectors remain the sole verified success class and guide selection of what travels first. Ephemeral test keys receive chmod 600 and stay uncommitted. All activity uses testnets such as Sepolia or Bitcoin testnet. No real wallets, wallet backups, or private keys are touched. No mainnet sends occur. Nothing financial is automated without explicit Ariel review. Faucet funding stays manual and requires Ariel each time.

Lang-sync receives the prepared docs and examples in one minimal transfer. The process records the outcome against the scheduler scores for test_vectors and M milestones. Only plain ASCII text is used. The resulting document stays between 120 and 300 words and begins with its required heading. This sequence avoids repeated junk patches by confirming each step once before proceeding.
