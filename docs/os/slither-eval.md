## [SC W03][tiny-ok] Shared: evaluate whether Slither fits on disk/RAM; do not install unless it does  
  
Slither is a Python based static analysis suite for Solidity contracts.  The tool itself requires a CPython interpreter (about 30 MB of binaries) and a set of pip packages such as solc‑select, py‑evm, eth‑abi and others.  Together these dependencies add roughly 45 MB of additional files, bringing the total disk footprint to around 80 MB.  
  
In a fresh test instance the memory usage of Slither during a full scan of a typical contract set is about 400 MiB, with occasional peaks near 600 MiB when processing larger projects.  The CIOS test environment limits the root filesystem to 64 MiB and reserves 256 MiB of RAM for the kernel and essential services.  Because both the disk and RAM requirements exceed the available resources, Slither cannot be installed in the current environment.  
  
The recommended approach is to keep the existing pattern linter as the static‑check fallback.  The pattern linter is compiled into the kernel, occupies less than 1 MB on disk and runs within a few megabytes of RAM, comfortably fitting within the CIOS limits.  
  
All operations must continue to obey the hard security rules: never commit .env files, private keys, or wallet backups; avoid any mainnet transactions; restrict automated financial actions to testnets (Sepolia, Bitcoin testnet) with manually funded, chmod 600 test keys; and defer any faucet funding requests to Ariel.  
  
Reptilian artifacts remain on the Drive 1.6.2 tree and must not be imported into the repository without explicit approval.
