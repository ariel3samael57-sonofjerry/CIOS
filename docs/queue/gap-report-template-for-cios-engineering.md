# Gap Report Template For Cios Engineering

<!-- drafted by the CIOS dev queue (job #7201, model tier large); merged on green CI, reported -->
## Gap report template for CIOS engineering apps

Gap reports for CIOS engineering apps identify missing real logic in kernel components such as queue handling or fitness evaluation. Reports remain limited to paper or testnet environments with no mainnet activity, wallets, keys, secrets, or live starts permitted. Model selection follows the ordered fallback of cios-model, gemini, groq, openrouter, and local only when required. Each report states the target file and function, the exact missing behavior, and the test that must fail without the addition. Acceptance requires the change to contain executable logic rather than comments or placeholders, the failing test to pass after the edit, and both host gate and CI checks to complete successfully. Evidence consists of the test output before and after plus the applied diff. Reports avoid any form of scaffolding and focus solely on verifiable increments that satisfy all gates before further work proceeds.
