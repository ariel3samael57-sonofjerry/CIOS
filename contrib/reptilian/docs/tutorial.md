# Tutorial

<!-- drafted by the CIOS dev queue (job #358, model tier tiny); merged on green CI, reported -->
## [SC W24][tiny-ok] Reptilian: tutorial - from DSL to compiled test-contract on the local chain

Reptilian 1.6.2 provides a controlled path from domain-specific language definitions to compiled test contracts that execute only on the local chain. Work remains confined to the contrib/reptilian directory and its 22 crates. All steps respect additive file handling and require CI to pass before any merge.

Begin by defining the contract logic in the approved DSL syntax. The Reptilian tools translate the definition into an intermediate representation that the local compiler accepts. Compilation produces an artifact suitable for the test harness. Execution occurs exclusively against the local chain instance; no external networks are contacted.

Ephemeral test keys receive chmod 600 permissions and remain outside any committed paths. Faucet operations stay manual and require direct coordination with Ariel. No automation touches financial flows or real wallet material. Testnet references are limited to Sepolia or Bitcoin testnet when the local chain is not in use.

Each change follows the established review sequence. Host gates and unit tests must succeed before wider application. The process avoids rushed local shortcuts and favors stable remote validation when prior attempts indicate instability. The resulting contract artifact stays within the documented size and resource limits for the t3.micro environment.
