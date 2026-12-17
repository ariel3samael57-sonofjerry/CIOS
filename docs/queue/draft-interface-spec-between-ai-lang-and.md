# Draft Interface Spec Between Ai Lang And

<!-- drafted by the CIOS dev queue (job #14871, model tier large); merged on green CI, reported -->
## Draft interface spec between AI lang and testnet SC verifier

The interface routes AI lang contracts to the testnet smart-contract verifier through a narrow call path in kernel/claim.c and kernel/doc_target_validate.c. AI lang emits a job descriptor that the verifier consumes via run_one. The verifier executes only paper or testnet flows and rejects any mainnet references at the first token. Model selection follows the fixed chain cios-model then gemini then groq then openrouter then local, with each step returning a single status byte. Real logic must reside in the target file; comment-only or stub changes fail the host gate. Acceptance requires a test that passes only after the edit, plus CI green on the t3.micro guard. Evidence consists of the failing test log before the change and the unified diff that supplies the missing implementation. All artifacts remain additive in Drive and carry no secrets or live keys. The spec limits output to the minimal set of fields needed for verification and discards every unused token.
