# Draft Minimal Experiment Harness Spec Fo

<!-- drafted by the CIOS dev queue (job #5242, model tier large); merged on green CI, reported -->
## Draft minimal experiment harness spec for CIOS research kit

The harness supports paper-only experiment runs on CIOS version 0.99.0 kernel sources. It limits execution to test vectors and walk-forward sessions drawn from files such as kernel/test_walkforward.c and kernel/walkforward.c. All activity stays inside the documented scheduler scores for kind test_vectors and milestone markers. No mainnet access, live orders, or external keys appear at any stage.

The model selection follows a fixed fallback order: cios-model first, then gemini, groq, openrouter, and local only when prior steps return unusable output. Each call remains minimal, with token counts kept to the shortest complete prompt that yields a valid result. Output length is capped to avoid redundant text or repeated diagnostics.

Experiments invoke only the smallest set of kernel modules required, such as paper_fitness.c, paper_risk.c, and evolve.c. Results are recorded through existing journal and observe paths without new file creation or overwrite. The design enforces additive Drive writes and requires green CI status before any merge. All steps respect the t3.micro load guard and reject concurrent inference. The harness therefore produces repeatable, low-waste runs that align with logged success rates for test_vectors.
