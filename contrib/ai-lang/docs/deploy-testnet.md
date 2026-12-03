# Deploy Testnet

<!-- drafted by the CIOS dev queue (job #282, model tier mid); merged on green CI, reported -->
## Deploying to Sepolia Testnet

To deploy your application to the Sepolia testnet using the CIOS kernel, follow these steps:

1. **Prepare Your Environment**: Ensure that you have the necessary tools installed, including the CIOS compiler and any required dependencies.

2. **Configure Your Application**: Update your application's configuration files to point to the Sepolia testnet endpoint. This typically involves setting the `network` parameter to `sepolia`.

3. **Build Your Application**: Compile your application using the CIOS compiler. Make sure to use the correct build flags for the testnet environment.

4. **Deploy to Testnet**: Use the deployment script provided by CIOS to upload your application to the Sepolia testnet. The script will handle all the necessary steps, including generating test keys if needed.

5. **Verify Deployment**: Once deployed, verify that your application is running correctly on the Sepolia testnet. Check logs and monitor the application's behavior to ensure everything is functioning as expected.

**Important Notes**:
- Never interact with real wallets, wallet backups, or private keys during the testnet process.
- Do not send any funds to the testnet unless explicitly allowed by Ariel.
- All financial transactions must be manually approved by Ariel.
- Only use ephemeral test keys, which should be stored securely with permissions set to `chmod 600`.
- Faucet funding must be manually requested from Ariel.
- Any Reptilian work should remain on the Drive 1.6.2 tree on this server. Do not import Reptilian versions into the repo v1.0 without explicit approval from Ariel.
- AI language development should occur within the `contrib/ai-lang/` directory.

By following these guidelines, you can safely deploy your application to the Sepolia testnet while adhering to all security and procedural requirements.
