# Draft Web4 Research Note On Identity Pri

<!-- drafted by the CIOS dev queue (job #4905, model tier large); merged on green CI, reported -->
## Draft Web4 research note on identity primitives

This research note defines core identity primitives for Web4 contexts under strict paper and testnet limits. All definitions remain isolated from any live deployment paths. The cios-model supplies the primary evaluation route with an ordered fallback sequence of gemini then groq then openrouter and finally local execution. Primitives center on verification steps drawn from kernel user handling and access structures already present in the source tree. Focus stays on session isolation and basic claim validation without external dependencies. Evaluation proceeds through repeated static checks and simulated workloads only. Each primitive receives scoring based on consistency across test vectors and avoidance of boundary violations. Documentation updates follow additive patterns that preserve existing kernel files. The slice supports later refinement once additional test outcomes become available. All statements avoid any reference to production assets or external keys.
