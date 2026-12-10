# Write Design Doc For Matrix Inversion In

<!-- drafted by the CIOS dev queue (job #6408, model tier large); merged on green CI, reported -->
## Design for Matrix Inversion in Skynet ENGRES

This document outlines the plan to close the matrix inversion capability gap in Skynet via the ENGRES dimensional check path. Work remains restricted to paper and testnet environments with no mainnet activity, wallets, keys, or live services. The implementation will use cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution. Real logic must be placed directly in the target file rather than stubs or comments. Tests will be added that fail before the change and pass after, followed by host gate verification and full CI passage. Evidence will consist of captured test output plus the exact unified diff. The approach follows all recorded development practices by producing a minimal, additive document that starts with a heading, stays within word limits, and avoids any code fences or redundant text. Changes target kernel/engres.c and related test files only.
