# Document Ai Lang 1 0 Vs 1 1 Differences

<!-- drafted by the CIOS dev queue (job #12463, model tier large); merged on green CI, reported -->
## Document AI lang 1.0 vs 1.1 differences

AI lang 1.0 supplied a minimal bytecode interface through bytecode_syscall.c for kernel calls in freestanding C11 environments. Version 1.1 extends this with direct hooks into fixed-point fitness logic from evolve.c and diversity penalties from evolve_diversity.c. The update replaces loose sequence rings in observe.c with stricter journal timestamps via sys_journal_timestamp.c. Error paths now route through exception_handler in except.c instead of direct panic calls. Paper-only test vectors confirm stability under walk_forward_expanding checks without altering main kernel flows. Fallback model chain uses cios-model first, then gemini, groq, openrouter, and local last. All comparisons remain research and testnet scoped. No deployment paths or external keys appear in either version. Evidence consists of rolling beta tests from paper_fitness.c that pass only after the 1.1 logic merge. Host gate and CI remain green on the documented changes.
