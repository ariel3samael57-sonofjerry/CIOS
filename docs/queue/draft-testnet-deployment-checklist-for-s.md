# Draft Testnet Deployment Checklist For S

<!-- drafted by the CIOS dev queue (job #13258, model tier large); merged on green CI, reported -->
## Draft testnet deployment checklist for SC jobs

This section defines a controlled paper or testnet process for smart contract jobs in CIOS 0.99.0. All steps remain offline from mainnet and exclude any real wallets, keys, or live orders. Begin by selecting the cios-model with the ordered fallback chain of gemini, groq, openrouter, and local only when prior options are unavailable. 

Prepare the target file in kernel/ with complete logic that passes compilation and basic execution checks. Confirm that existing tests fail without the intended change and that the host gate plus full CI pipeline both report green status. Collect evidence as raw test output logs paired with the exact unified diff that produced the result. 

Limit every action to additive edits that satisfy the 100-450 word bound and plain ASCII format. Verify the change supplies real behavior rather than stubs or comments. Record the outcome under the current scheduler metrics before advancing to the next job. This sequence ensures repeatable, minimal-risk progress on testnet targets only.
