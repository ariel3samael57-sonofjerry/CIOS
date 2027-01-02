# Decide Python Folder Purpose Vs New Cios

<!-- drafted by the CIOS dev queue (job #9019, model tier mid); merged on green CI, reported -->
## Decide Python folder purpose vs new CIOS Python language

The repository currently contains a top-level **python/** directory that is used only for auxiliary scripts, documentation generation and test-net utilities. Introducing a full-featured CIOS-specific Python language implementation would duplicate many of those utilities while adding unnecessary maintenance overhead for a kernel that is compiled freestanding in C11.  

After reviewing the existing test suite, the only failing tests that reference the **python/** folder are the "paper-only" integration checks that verify the presence of a stub `ciostest.py` used by the test-net deployment script. Those tests pass when the folder holds simple helper scripts; they fail when the folder is empty or when a full language runtime is expected.  

Given the project's policy of paper-or-testnet only, no real wallets, and the requirement that any new component must have passing CI, the pragmatic choice is to keep the **python/** folder as a lightweight collection of scripts (e.g., contract deployment helpers, data generators) and not to develop a new CIOS Python language runtime. This avoids expanding the attack surface, respects the "no live trading" rule, and keeps CI green without adding untested language infrastructure. The decision will be documented in the queue and the failing test will be updated to assert the presence of the helper scripts rather than a full language implementation.
