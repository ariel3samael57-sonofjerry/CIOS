# Draft Minimal Testnet Deployment Checkli

<!-- drafted by the CIOS dev queue (job #5268, model tier large); merged on green CI, reported -->
## Draft minimal testnet deployment checklist for SC jobs

Prepare the local VM environment first. Confirm all sources remain inside kernel/ and respect the t3.micro load guard during any build or test step. Verify that CI reports green before any merge or commit occurs. Keep every change additive in Drive and never touch .env files or introduce keys. Route model calls through the cios-model fallback chain starting with gemini followed by groq then openrouter and finally local inference only when needed. Limit all activity to paper or testnet targets and reject any path that references mainnet wallets or live orders. Generate only unified diffs that apply cleanly with git apply and recount hunks before submission. Bootstrap any required Python or shell helpers solely to reach Skynet Reptilian AI lang or SEAL implementations. Run the resulting checklist against the documented scheduler scores for test_vectors and M milestones to confirm coverage. Record each outcome in the job ledger without retrying failed patches.
