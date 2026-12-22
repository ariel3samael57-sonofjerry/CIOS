# Document Gap Report Process For Engineer

<!-- drafted by the CIOS dev queue (job #12587, model tier mid); merged on green CI, reported -->
## Document gap report process for engineering apps in CIOS

When an engineering application written in a CIOS language lacks documentation, the engineer initiates the process by running `cios-model`. If `cios-model` fails or times out, the request is passed to `gemini`, followed by `groq`, and then `openrouter`. Fallbacks ensure all work remains within paper or testnet boundaries, avoiding any external network calls that could impact live systems.

Upon receiving the proposed changes, the engineer must verify that they introduce executable logic into the target file, without using stubs, comment-only, or scaffolding diffs. The engineer then runs the relevant test suite to confirm that the application fails without the update and succeeds after it. Additionally, the host gate must approve the changes, and the entire CI pipeline must complete successfully.

To support the acceptance of the changes, the engineer must provide evidence consisting of the test output logs and the exact diff that demonstrates the successful implementation. This ensures that the documentation gap has been closed effectively, enhancing the reliability and maintainability of the CIOS applications.
