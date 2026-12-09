# Draft Testnet Sc Deployment Checklist Fo

<!-- drafted by the CIOS dev queue (job #4867, model tier large); merged on green CI, reported -->
## Draft testnet SC deployment checklist for AI lang contracts

Prepare the deployment plan for AI lang contracts using only testnet verification paths. Select cios-model first, then fall back through gemini, groq, openrouter, and local execution if needed. Limit all actions to paper or testnet environments with no mainnet access, real wallets, keys, or live starts. Verify each step against CI status before any local commit. Keep file changes additive and minimal so that unified diffs apply cleanly without three-way merges. Route modifications through AI lang or SEAL layers rather than direct Python or shell edits unless bootstrapping is required. Confirm that no secrets or environment files enter the repository. Run all checks under the t3.micro load guard and avoid concurrent inference tasks. Record outcomes only after green CI results. Maintain strict separation between test artifacts and any production paths.
