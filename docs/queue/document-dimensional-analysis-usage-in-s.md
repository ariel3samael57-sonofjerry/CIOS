# Document Dimensional Analysis Usage In S

<!-- drafted by the CIOS dev queue (job #12962, model tier large); merged on green CI, reported -->
## Dimensional Analysis Usage in SEAL Calculator Example

The SEAL calculator applies dimensional analysis via the ENGRES check present in kernel sources. This enforces unit consistency during paper evaluations of fitness metrics such as profit factor and drawdown. All activity stays limited to testnet or simulated runs with no live elements permitted. Invocation occurs through the cios-model chain that begins with gemini, proceeds to groq, then openrouter, and ends at local execution when needed. The check runs before any rolling beta or regime calculations to avoid invalid combinations. Tests exercise the full path and fail when the dimensional step is absent, confirming real logic rather than placeholders. Host gate evaluation plus continuous integration must both report green status. Evidence includes captured test output showing the failure mode and the minimal unified diff that introduces the required call. The resulting document records the exact sequence and constraints for future reference.
