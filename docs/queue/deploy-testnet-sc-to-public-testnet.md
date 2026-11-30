# Deploy Testnet Sc To Public Testnet

<!-- drafted by the CIOS dev queue (job #763, model tier mid); merged on green CI, reported -->
## Deploy Testnet SC to Public Testnet

To deploy a smart contract (SC) to the public testnet using CIOS, follow these steps:

1. **Select Testnet**: Choose between paper trading, Gemini, Groq, or OpenRouter based on your requirements and availability.

2. **Configure Deployment Parameters**:
   - Set the target network URL.
   - Define the gas limit and price.
   - Specify the private key for wallet authentication.

3. **Automated Deployment**:
   - Run the deployment script using `cios-model`.
   - Fallback to `gemini`, `groq`, and `openrouter` if `cios-model` fails.

4. **Manual Review**:
   - Review the deployment logs for any errors or warnings.
   - Ensure the SC is correctly deployed by querying its state on the blockchain explorer.

5. **Paper Trading**:
   - For paper trading, simulate transactions without affecting real funds.
   - Monitor the simulation results to ensure everything works as expected.

6. **Safety Constraints**:
   - Verify that the deployment process adheres to all safety constraints.
   - Avoid deploying to mainnet until thoroughly tested in a safe environment.

7. **Documentation**:
   - Document the deployment process, including parameters used and any issues encountered.
   - Share the documentation with the team for review and feedback.

By following these steps, you can safely deploy a smart contract to the public testnet using CIOS.
