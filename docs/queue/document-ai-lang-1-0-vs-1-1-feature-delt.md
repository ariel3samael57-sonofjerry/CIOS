# Document Ai Lang 1 0 Vs 1 1 Feature Delt

<!-- drafted by the CIOS dev queue (job #11668, model tier large); merged on green CI, reported -->
## Document AI lang 1.0 vs 1.1 feature delta

AI lang support in CIOS 0.99.0 centers on freestanding C11 modules for agent training and testnet validation. Version 1.0 provided basic TD3 safety-example generation and contract stubs limited to paper environments. Version 1.1 extends this with regime detection via walk-forward expanding tests, fixed-point fitness scoring, and diversity penalties applied to population updates. Additional paper-only elements cover drawdown checks, partial-fill models, and kelly variants that operate without mainnet access. All modifications follow additive drive rules and require green CI before merge. Test vectors remain the highest-scoring job kind at 0.57. No secrets, keys, or live orders appear in any path. The delta keeps every token minimal while ensuring tests fail without the logic change. Host gates and scheduler milestones confirm stability across 198 logged outcomes.
