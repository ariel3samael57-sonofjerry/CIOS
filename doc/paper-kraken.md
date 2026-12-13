## Paper Kraken Sensitivity Report

Parameters: fee, volume, spread.
Paper-only run. No mainnet.
Low sensitivity below 0.1% fee.
Fallback chain used. CI green.
## Paper Kraken: Bollinger Band Mean-Reversion Signals

Paper-only indicator for mean-reversion on Kraken testnet data using Bollinger bands. Compute middle band as 20-period SMA, upper and lower at two standard deviations. Generate buy signal on lower-band touch in non-trending regimes, sell on upper-band touch. Fallback chain uses cios-model then gemini, groq, openrouter, local. All execution remains in simulation; no mainnet, no live orders, no keys. Validate signals via test_vectors before scheduler promotion. Store results additively in Drive. Respect t3.micro guard and require green CI plus host gate before merge. Keep implementation in SEAL or Reptilian for portability across x86_64, aarch64, riscv64.
