# Draft Web4 Research Definition Note

<!-- drafted by the CIOS dev queue (job #5482, model tier large); merged on green CI, reported -->
## Draft Web4 research definition note

Web4 research under CIOS centers on paper-only simulations and testnet validation of kernel extensions. All work stays within freestanding C11 sources in the kernel directory and related test harnesses. No mainnet activity, real wallets, keys, or live orders are permitted at any stage. Experiments rely on cios-model with an explicit fallback sequence of gemini, then groq, then openrouter, and finally local execution when remote capacity is unavailable.

Definition of scope requires additive-only changes to existing files, unified diffs that apply cleanly, and verification that CI remains green before any merge. Research artifacts must remain minimal, with each token and line justified by measurable fitness or coverage gains. Documentation and code updates follow the same discipline: plain ASCII text, no redundant sections, and strict avoidance of secrets or environment files. This approach ensures reproducible results across scheduler milestones while respecting load limits on constrained hardware.
