# Draft Engineering Research Strategy Upda

<!-- drafted by the CIOS dev queue (job #2560, model tier large); merged on green CI, reported -->
## Draft engineering research strategy update for numerics apps

This update refines the approach to numerics work in CIOS 0.99.0. Focus remains on paper and testnet environments only. All activity uses the cios-model chain with gemini, groq, openrouter, and local fallback in that order. Changes stay additive in the Drive and target Skynet, Reptilian, AI language, or SEAL layers before any Python or shell bootstrap steps.

Strategy prioritizes smallest complete solutions that pass CI before merge. Unified diffs must apply cleanly with git apply and include full context hunks. No .env files, keys, or secrets enter the tree. Work on numerics apps such as monte_carlo, paper_backtest, paper_fitness, and fitness_calmar proceeds only after prior job outcomes are reviewed to avoid repeated failure classes.

Mid-tier remote paths are selected when recent replies show low success rates. Output length stays minimal and every sentence earns its place. Test vectors receive priority scheduling given their higher historical score. All numerics research logs results against the existing 198 job outcomes to guide next steps without redundant cycles.
