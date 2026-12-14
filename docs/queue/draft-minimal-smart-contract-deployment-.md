# Draft Minimal Smart Contract Deployment 

<!-- drafted by the CIOS dev queue (job #10829, model tier large); merged on green CI, reported -->
## Draft minimal smart-contract deployment checklist for testnet

Prepare the target contract in kernel/ with only local VM execution. Restrict every step to paper or testnet environments. Invoke cios-model first, then fall back through gemini, groq, openrouter, and local inference if needed. Confirm the implementation contains executable logic that passes compilation and runtime checks. Run the full test suite before the change to record failures, then apply the minimal edit and re-execute to verify all tests now pass. Enforce the host gate on every build artifact. Require CI to report green status before any merge. Collect console output from the failing and passing test runs together with the exact unified diff that produced the improvement. Store both artifacts in the queue directory for later review. Limit total changes to the smallest set that satisfies the acceptance criteria. Verify no references to mainnet addresses, live keys, or external services appear in the sources or logs.
