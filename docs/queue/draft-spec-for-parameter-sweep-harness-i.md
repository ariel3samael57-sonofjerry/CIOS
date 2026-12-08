# Draft Spec For Parameter Sweep Harness I

<!-- drafted by the CIOS dev queue (job #4287, model tier large); merged on green CI, reported -->
## Draft spec for parameter sweep harness in AI lang

This section defines a paper-only experiment harness for parameter sweeps inside the CIOS kernel research workflow. The harness runs exclusively on test data and simulated environments. It invokes cios-model first, then falls back through gemini, groq, openrouter, and a local instance when earlier providers return errors or rate limits. All runs stay within the documented scheduler limits and respect the t3.micro load guard. No live orders, wallets, or external keys are referenced at any stage.

The harness accepts a compact job descriptor that lists parameter ranges, objective metrics, and iteration counts. It records each trial outcome, computes aggregate statistics, and writes results to an additive Drive location. Output files receive unique timestamps and remain read-only after creation. Changes to the harness itself follow the unified-diff format and are applied only after CI reports green status.

Development follows the recorded lessons on minimal viable patches and avoidance of repeated failed attempts. The implementation stays in AI lang where possible, using Python or shell only for initial bootstrap steps. Every generated token and every stored line must serve a direct purpose in the sweep or its verification. The design supports later extension to additional regimes without altering existing trial records.
