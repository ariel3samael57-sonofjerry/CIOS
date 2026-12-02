# Languages And Kraken

<!-- drafted by the CIOS dev queue (job #456, model tier mid); merged on green CI, reported -->
## Languages and Kraken Bot

CIOS project documentation is kept in ~/cios/docs/. The CIOS language stack includes Skynet, Seal, Reptilian, AI lang, Borg, and Recon. These languages are documented by path under ~/cios/docs/, with no secret values, keys, or .env files stored there. Skynet, Reptilian, AI lang, and SEAL are preferred change surfaces for CIOS work. Borg and Recon are part of the same language family and follow the same paper/testnet-only constraints. CIOS version 0.99.0 kernel sources live in kernel/ and are freestanding C11.

The Kraken bot is paper-only. It never places live orders, never uses real wallets, and never touches mainnet. PaperGuard enforces paper-only operation. The self-dev loop lets Kraken propose and evaluate changes, but it remains inside paper/testnet limits. All documentation and logs are additive only; never delete or overwrite Drive files. Merge only when CI is green. Respect the t3.micro load guard and never run local LLM inference alongside evolve. Toolchain installs come only from the allowlist via ~/cios/bin/cios-toolchain. This section is documentation only and contains no secret values.
