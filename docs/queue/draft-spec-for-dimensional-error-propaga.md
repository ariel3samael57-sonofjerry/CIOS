# Draft Spec For Dimensional Error Propaga

<!-- drafted by the CIOS dev queue (job #4589, model tier large); merged on green CI, reported -->
## Draft spec for dimensional error propagation in SEAL contracts

This section closes a language feature gap for dimensional error propagation inside SEAL contracts on the CIOS kernel. The design targets paper and testnet environments only. No mainnet activity, real wallets, keys, or live orders are permitted at any stage.

The spec requires cios-model as primary inference path with ordered fallback to gemini, groq, openrouter, and local execution when needed. Propagation rules track unit consistency across arithmetic operations on fixed-point values drawn from kernel sources such as fitness and risk modules. Each contract must declare input dimensions at entry and verify output dimensions before return. Mismatch triggers a bounded error token rather than silent failure.

Implementation stays additive to existing kernel/ files. Changes appear only in SEAL-related paths and avoid any overwrite of prior Drive content. Unified diffs must remain minimal and apply cleanly under git apply. All validation occurs through test_vectors and paper backtest runs. Success metrics follow recorded scheduler scores for test_vectors and related milestones. The approach favors mid-remote model routing over local shortcuts to maintain consistency with prior ledger observations on patch quality.
