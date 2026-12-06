## Testnet ERC-20 Deployment Checklist for AI-lang

- Prefer cios-model then gemini/groq/openrouter/local fallback.
- Run local VM verification before any deploy step.
- Paper/testnet only; no mainnet, keys, or live orders.
- Merge only on green CI; additive Drive changes.
- Emit recountable unified diffs; no 3-way merges.
- Keep docs 100-450 words, plain ASCII, start with ## heading.
- Update scheduler scores only via test_vectors or M milestones.
