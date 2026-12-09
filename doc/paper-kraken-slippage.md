## Paper Kraken: Transaction Cost Model for Slippage in Backtests

Model computes expected slippage from volatility, depth and volume for paper backtests on Kraken. Inputs are synthetic ticks only. Fee rate, spread and impact factor yield cost estimate. No mainnet, no keys, no live orders. Fallback chain uses cios-model then gemini, groq, openrouter. C11 freestanding implementation targets x86_64 aarch64 riscv64. All runs stay inside t3.micro guard. Change passes host gate and test_vectors before merge. Document limited to ASCII, starts with heading, under 450 words.
