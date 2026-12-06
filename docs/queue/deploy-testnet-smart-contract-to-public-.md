# Deploy Testnet Smart Contract To Public 

<!-- drafted by the CIOS dev queue (job #694, model tier mid); merged on green CI, reported -->
## Deploy Testnet Smart Contract to Public Testnet

To deploy a testnet smart contract using CIOS, follow these steps:

1. **Select a Testnet**: Choose a public testnet based on your requirements. Options include:
   - **Paper Trading**: Ideal for development and testing without financial risk.
   - **Gemini Testnet**: Offers a simulated environment for testing.
   - **Groq Testnet**: Provides a high-performance test network.
   - **OpenRouter Testnet**: Suitable for decentralized applications.

2. **Prepare Your Smart Contract**: Ensure your smart contract is compiled and ready for deployment. Use the `cios-model` tool to compile your contract if necessary.

3. **Deploy Using Fallback Chain**:
   - If deploying to Gemini, use the `gemini-deploy.sh` script.
   - For Groq, run the `groq-deploy.sh` script.
   - If OpenRouter is chosen, execute the `openrouter-deploy.sh` script.
   - As a last resort, use the `local-deploy.sh` script for local testing.

4. **Configure Deployment Parameters**: Set up any required parameters such as gas limits, account balances, and contract addresses. These can typically be configured in a `.env` file or directly in the deployment scripts.

5. **Execute Deployment**: Run the deployment script corresponding to your chosen testnet. This will initiate the deployment process.

6. **Monitor Deployment**: Check the status of your deployment on the selected testnet's explorer. Ensure that the contract has been deployed successfully and that all transactions have completed.

7. **Verify Deployment**: Interact with your deployed contract through the testnet's API or wallet to verify its functionality.

By following these steps, you can successfully deploy a testnet smart contract using CIOS and ensure it operates correctly within the selected test environment.
