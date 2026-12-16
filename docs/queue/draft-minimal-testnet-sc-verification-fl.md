# Draft Minimal Testnet Sc Verification Fl

<!-- drafted by the CIOS dev queue (job #13452, model tier large); merged on green CI, reported -->
## Draft minimal testnet SC verification flow doc

The flow begins with a job claim that targets a single kernel source file containing smart-contract logic. The selected model chain runs first through cios-model, then falls back to gemini, groq, openrouter, and finally a local instance only when prior steps return empty or invalid output. Each step produces a minimal unified diff that adds executable verification code rather than comments or placeholders.

A test harness is executed before the change; it must fail. After the diff is applied the same harness must pass and report concrete numeric results. The host gate script then checks that no secrets, mainnet references, or live-wallet calls exist in the tree. Only when the gate and CI both report green is the result recorded.

Evidence consists of the failing test log, the passing test log, and the exact diff that produced the transition. The entire record stays under 300 words and uses only plain ASCII. No further files are modified.
