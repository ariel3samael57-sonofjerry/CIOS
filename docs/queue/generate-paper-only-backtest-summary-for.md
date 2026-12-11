# Generate Paper Only Backtest Summary For

<!-- drafted by the CIOS dev queue (job #7502, model tier large); merged on green CI, reported -->
## Generate paper-only backtest summary for 50 strategies

This procedure produces a summary of backtest results across fifty strategies using only paper or testnet data. All operations remain offline from live markets. The workflow invokes cios-model first through the gemini endpoint, then falls back to groq, openrouter, and finally a local instance if prior calls return errors or incomplete output.

The target file receives concrete logic that computes aggregate metrics such as profit factor, maximum drawdown, and regime-adjusted scores. No placeholder functions or comment blocks satisfy acceptance. A failing test case must exist before the edit; the test passes only after the change supplies the required calculation path. The host gate runs after the edit and confirms both the test result and absence of runtime faults.

Evidence consists of the captured test output log together with the exact unified diff that introduced the logic. The document records the model chain order, the paper-only constraint, and the requirement that CI remains green before any further queue advancement. All steps avoid external keys, wallet access, or production endpoints.
