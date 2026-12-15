# Write Design Note For Units Aware Calcul

<!-- drafted by the CIOS dev queue (job #11530, model tier large); merged on green CI, reported -->
## Units-Aware Calculator Design for SEAL

The units-aware calculator adds dimensional analysis to SEAL expressions used in CIOS kernel test vectors. It tracks base units such as length, time, mass, and derived units during evaluation. All operations remain paper-only and testnet scoped. No mainnet activity, wallets, keys, or live orders are involved at any stage.

The implementation places real logic inside the target SEAL evaluator rather than stubs or comments. A new units table maps symbols to exponents and enforces addition only on matching dimensions. Multiplication and division update exponents according to standard rules. Division by zero and incompatible unit addition trigger explicit errors that existing tests already expect to catch.

Fallback model chain runs cios-model first, then gemini, groq, openrouter, and local only when prior steps fail. Acceptance requires the change to make previously failing tests pass, host gate checks to succeed, and CI to remain green. Evidence consists of test output logs plus the exact unified diff that introduced the logic. The design keeps total added lines minimal and avoids any overwrite of existing Drive files.
