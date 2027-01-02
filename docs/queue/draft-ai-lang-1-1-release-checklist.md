# Draft Ai Lang 1 1 Release Checklist

<!-- drafted by the CIOS dev queue (job #8927, model tier mid); merged on green CI, reported -->
## Draft AI lang 1.1 release checklist

- **Scope**: Research-only paper or testnet implementation. No mainnet deployment, no real wallets, keys, or secrets.  
- **Model fallback chain**: Primary call to `cios-model`; if unavailable, fall back to Gemini, then Groq, then OpenRouter, finally a local stub.  
- **Acceptance criteria**  
  1. The target file contains real, executable logic - no placeholder comments or scaffolding.  
  2. Automated tests must fail on the baseline commit and pass after the change.  
  3. Host-gate verification succeeds and CI pipeline reports green.  
- **Evidence required**  
  - Console output showing failing tests before the patch and passing tests after.  
  - Unified diff (`git apply` compatible) that introduces the functional change.  
- **Process notes**  
  - All changes are additive; never delete or overwrite existing files.  
  - Keep the diff minimal - only the lines required for the new logic.  
  - Do not introduce new secrets into the repository.  
  - Ensure CI does not mask failures; do not weaken tests to achieve green status.  

## Mistakes ledger (2027-01-01 ET)

- (ledger:junk-patch:2027-01-01) class `junk-patch` seen 38 time(s) in the last 24h.  
- (ledger:timeout:2027-01-01) class `timeout` seen 3 time(s) in the last 24h.  

When a backend times out, immediately switch to the next remote in the fallback chain instead of extending the call duration. This keeps the checklist execution within token-honesty limits and avoids waste.
