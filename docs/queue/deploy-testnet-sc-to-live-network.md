# Deploy Testnet Sc To Live Network

<!-- drafted by the CIOS dev queue (job #828, model tier mid); merged on green CI, reported -->
## Deploy Testnet SC to Live Network

Deploying smart contracts (SC) from a testnet to a live network is a critical step that requires meticulous planning and execution. Before proceeding, ensure you have thoroughly reviewed the testnet environment and confirmed that all functionalities work as expected.

To facilitate this transition, we recommend using the `cios-model` with fallback chains in the following order:

1. **Gemini**: As the primary fallback, Gemini provides robust infrastructure and reliability for deploying SCs.
2. **Groq**: If Gemini encounters issues, Groq offers advanced computational capabilities that can handle complex SC deployments.
3. **OpenRouter**: OpenRouter serves as a secondary fallback, providing additional resources if both Gemini and Groq fail.
4. **Local Environment**: As a last resort, deploying locally ensures minimal risk but may limit scalability and performance.

Before initiating the deployment, please review the current state of your testnet and ensure that all dependencies are correctly configured. Additionally, verify that your SCs are compatible with the live network's protocol and security standards.

For paper trading, simulate the deployment process using the chosen fallback chains to ensure everything functions smoothly without affecting real assets. Once satisfied, proceed with the actual deployment, adhering strictly to the outlined fallback strategy.

**Important Note:** This deployment process is subject to human approval due to its significance. Ensure that all stakeholders are informed and agree to the deployment plan before proceeding.
