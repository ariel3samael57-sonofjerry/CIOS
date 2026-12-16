# Document Engineering App Gap Closure Wor

<!-- drafted by the CIOS dev queue (job #14385, model tier large); merged on green CI, reported -->
## Document engineering app gap closure workflow for CIOS

The workflow begins by loading the target engineering app source under kernel/ and running the host gate plus CI checks to confirm current failures. The cios-model is invoked first, with automatic fallback to gemini, then groq, then openrouter, and finally local execution only if prior steps return no usable result. All activity remains restricted to paper or testnet environments.

A minimal unified diff is generated that inserts real executable logic into the target file. The change must cause previously failing tests to pass while leaving no stubs or comment-only scaffolding. Test output is captured before and after the edit to supply direct evidence of the gap closure.

The resulting document records the exact diff, the failing test command, the passing test command, and the CI green status. Only additive updates are written to the queue file. The process repeats only when the prior run produced a junk patch or format error, selecting the next model in the chain to avoid repetition. Word count and plain ASCII punctuation are enforced on every output.
