# Write Design Doc For Linalg Gap Report F

<!-- drafted by the CIOS dev queue (job #3715, model tier large); merged on green CI, reported -->
## Design for Linalg Gap Report from SEAL ODE Application

The design produces a focused report on linear algebra gaps found by the SEAL ODE application during prior engineering runs against the CIOS kernel. Execution starts with the cios-model and follows the fallback order gemini, groq, openrouter, then local only when required. All activity stays within paper or testnet bounds. The report opens with a summary of observed shortfalls in matrix and vector routines, then lists each gap by source file and line range drawn from kernel sources such as evolve.c, learn.c, and paper_fitness.c. For every entry the document records the expected operation, measured deviation, and a minimal test vector that reproduces the issue. Generation reuses cached solver outputs to avoid repeated work. The completed report is placed in the documentation queue for review. No further kernel changes occur until the report passes validation.
