## Naming decision for "Satan" and "Skull" placeholders

The CIOS 0.99.0 source tree lists no kernel file or interface named "Satan" or "Skull". In the language work these terms are placeholders, not services, binaries, wallets, or network endpoints. They mark experimental language constructs and test fixtures outside the freestanding C11 kernel proper. Because the names are ambiguous and may be problematic in documentation and review, this section records a rename decision rather than preserving them as public labels.

Decision: retire both names from new documentation and testnet-only fixtures. Use the neutral placeholder "Sentinel" for the guard or validation placeholder formerly called "Satan", and "Skeleton" for the structural placeholder formerly called "Skull". Existing references may remain only in historical notes until a follow-up cleanup. No kernel source file is renamed by this decision. The rename is documentation and testnet scope only.

Scope and safety: this work is paper or testnet only. It does not authorize mainnet use, real wallets, keys, secrets, live orders, or start-live behavior. Report the rename in the next CIOS documentation update.
