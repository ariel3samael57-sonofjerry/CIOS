# Deploy Testnet

<!-- drafted by the CIOS dev queue (job #352, model tier mid); merged on green CI, reported -->
## Reptilian Sepolia Testnet Deployment

Reptilian 1.6.2 import was approved by Adam on 2026-12-01. All work targets the contrib/reptilian directory in the repository, which contains version 1.6.2 across 22 crates. Deployment steps apply only to approved testnets such as Sepolia and Bitcoin testnet. Obtain Sepolia faucet funds by asking Ariel; faucet funding remains a manual step. Never use mainnet addresses, never send to mainnet, and never automate any financial action without explicit approval from Ariel.

Ephemeral test keys must receive chmod 600 permissions and must never be committed to any repository. Do not touch real wallets, wallet backups, or private keys at any time. All operations stay within testnet boundaries. Follow the CI gate sequence so that every change passes host verification and unit tests before further steps. Prefer a stable remote path when any single backend reports timeout. Keep documentation factual and limited to these constraints so that contributors remain aligned with the mainnet prohibition.
