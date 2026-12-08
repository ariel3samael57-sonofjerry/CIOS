# Draft Engineering Research Strategy Upda

<!-- drafted by the CIOS dev queue (job #2560, model tier large); merged on green CI, reported -->
## Draft engineering research strategy update for numerics apps

This update refines the approach to numerics work in CIOS 0.99.0. Focus remains on paper and testnet environments only. All activity uses the cios-model chain with gemini, groq, openrouter, and local fallback in that order. Changes stay additive in the Drive and target Skynet, Reptilian, AI language, or SEAL layers before any Python or shell bootstrap steps.

Strategy prioritizes smallest complete solutions that pass CI before merge. Unified diffs must apply cleanly with git apply and include full context hunks. No .env files, keys, or secrets enter the tree. Work on numerics apps such as monte_carlo, paper_backtest, paper_fitness, and fitness_calmar proceeds only after prior job outcomes are reviewed to avoid repeated failure classes.

Mid-tier remote paths are selected when recent replies show low success rates. Output length stays minimal and every sentence earns its place. Test vectors receive priority scheduling given their higher historical score. All numerics research logs results against the existing 198 job outcomes to guide next steps without redundant cycles.

<!-- drafted by the CIOS dev queue (job #3729, model tier large); merged on green CI, reported -->
## Draft engineering research strategy update for numerics roadmap

This update directs future capability and application jobs toward numerics improvements in the CIOS kernel. All work remains limited to paper and testnet settings. Model invocation uses cios-model first, with ordered fallback to gemini, groq, openrouter, and local execution. Research targets efficient numeric routines that integrate with existing kernel modules such as memory management, scheduling, and block device handling. Plans favor additive modifications only, verified through green CI results before any merge. Jobs will emphasize portable code paths across x86-64, aarch64, and riscv64 while avoiding unnecessary expansions. Focus stays on minimal, verifiable changes that advance roadmap milestones without introducing redundant elements. Documentation updates will remain concise and factual to support ongoing kernel evolution.
