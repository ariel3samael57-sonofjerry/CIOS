# Web3 Deploy Testnet

<!-- drafted by the CIOS dev queue (job #317, model tier mid); merged on green CI, reported -->
## Skynet: Deploying to Sepolia Testnet

To deploy your application to the Sepolia testnet using Skynet, follow these steps:

1. **Set Up Your Environment**:
   - Ensure you have Python installed on your machine.
   - Clone the CIOS repository if you haven't already.

2. **Install Dependencies**:
   - Navigate to the `lang/skynet` directory.
   - Install the required packages by running `pip install web3`.

3. **Create a Web3 Module**:
   - Under `lang/skynet/skynet`, create a new directory named `web3`.
   - Inside this directory, create a Python file named `deploy.py`.

4. **Write Deployment Script**:
   - In `deploy.py`, write a script that uses the `web3` library to interact with the Ethereum blockchain.
   - Ensure all sensitive operations like sending transactions are handled securely and manually.

5. **Test Your Deployment**:
   - Create a pytest file named `test_deploy.py` under `lang/skynet/tests/`.
   - Write tests to verify that your deployment script works correctly on the Sepolia testnet.

6. **Deploy to Sepolia**:
   - Before deploying, ensure you have enough funds in your Sepolia testnet account.
   - Run your deployment script to deploy your application to the Sepolia testnet.

7. **Prohibition on Mainnet**:
   - Never deploy to the Ethereum mainnet using Skynet.
   - All deployments must be done on testnets like Sepolia or Bitcoin testnet.

8. **Security Measures**:
   - Keep all test keys secure and never commit them to version control.
   - Use a faucet to fund your testnet account when needed.
   - Follow strict security protocols to prevent unauthorized access.

By following these steps, you can safely deploy your application to the Sepolia testnet using Skynet while adhering to all safety guidelines.
