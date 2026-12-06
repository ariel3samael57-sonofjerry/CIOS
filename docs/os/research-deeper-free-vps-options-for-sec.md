# Research Deeper Free Vps Options For Sec

<!-- drafted by the CIOS dev queue (job #467, model tier mid); merged on green CI, reported -->
## Design

The second CIOS worker requires a free virtual private server capable of running the kernel in a virtualized environment. The primary design constraint is the t3.micro load guard, which mandates that local LLM inference never runs alongside the evolve process. Consequently, the selected VPS must provide sufficient CPU and memory headroom to handle kernel compilation and test execution without triggering resource exhaustion. The worker will operate in a paper or testnet context only, strictly prohibiting mainnet access, live trading, or the use of real wallets.

The architecture assumes a minimal footprint to respect the 2GB tool budget and 70% disk usage limits. The VPS must support the installation of allowlisted toolchains via the cios-toolchain script, utilizing official GitHub releases with checksums rather than insecure curl-pipe-bash methods. Network configuration should allow for standard CI operations, including git apply for unified diffs and basic network testing for the kernel's networking stack. The design prioritizes stability and reproducibility, ensuring that the worker can independently verify job outcomes without interfering with the primary scheduler.

Security is paramount; the VPS must not store secrets, keys, or .env files. All operations are additive, meaning no existing Drive files are deleted or overwritten. The worker will focus on specific job kinds, such as test_vectors and smart-contract simulations, which have shown higher success rates in previous logs. By isolating this worker on a separate free instance, the system maintains resilience against single-point failures while adhering to the strict operational constraints of the CIOS ecosystem. This approach ensures that the second worker complements the primary system without introducing unnecessary complexity or risk.
