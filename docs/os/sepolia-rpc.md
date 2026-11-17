# Sepolia Rpc

<!-- drafted by the CIOS dev queue (job #248, model tier mid); needs human review -->
## [SC W02][tiny-ok] Shared: Sepolia public-RPC read-only config; forbid mainnet chain ids

This section defines the strict read-only configuration for Sepolia public RPC endpoints within the CIOS kernel environment. The system is explicitly restricted to testnet operations, specifically Ethereum Sepolia and Bitcoin testnet. Any attempt to connect to mainnet chain ID 1 or Bitcoin mainnet must be immediately refused by the kernel’s network stack. This prohibition is absolute and enforced at the driver level to prevent accidental or malicious financial transactions.

All interactions with these endpoints are strictly read-only. The kernel does not support, and must never execute, any write operations, transaction broadcasts, or state modifications against these networks. No real wallets, wallet backups, or private keys are ever touched, stored, or processed by this subsystem. Financial automation is prohibited; no financial actions are automated without explicit manual approval from Ariel.

Ephemeral test keys, if generated for local testing, must be secured with file permissions set to 600 and must never be committed to the repository. Faucet funding for test assets is a manual process requiring direct request to Ariel; the kernel does not automate funding requests.

Reptilian-related work remains isolated on the Drive 1.6.2 tree on this server. Do not import Reptilian 1.2 or 1.6.2 components into the repository v1.0 without Ariel’s explicit authorization. This separation ensures that experimental or legacy code does not contaminate the stable kernel build. The focus remains on maintaining a secure, minimal, and auditable environment for testnet RPC interactions, adhering to the principle of least privilege and strict network isolation.
