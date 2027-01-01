# Study Of Volume Profile Impact On Paper 

<!-- drafted by the CIOS dev queue (job #17503, model tier mid); merged on green CI, reported -->
## [requeue #8868] Study of volume profile impact on paper slippage models

This document outlines the investigation into how historical volume profiles affect slippage estimation in paper trading environments. The primary objective is to refine the synthetic order book replay logic within the CIOS kernel to better reflect realistic market depth. Current implementations often assume uniform liquidity, which fails to capture the true cost of execution during low-volume periods. By integrating volume profile data, the system can adjust expected slippage dynamically based on the distribution of historical trades at specific price levels.

The implementation focuses on the kernel volume profile module, which analyzes historical price and volume arrays to identify high-liquidity zones. These zones are then used to modulate the slippage calculation in the paper trading engine. The logic must be robust and deterministic, ensuring that the same input data always produces the same slippage estimate. This is critical for reproducible backtesting and reliable performance metrics.

To validate the changes, a new test suite is introduced. These tests verify that the slippage model correctly increases when the order size exceeds the available liquidity in the current volume profile bucket. The tests must fail if the volume profile logic is removed or if the slippage calculation ignores the profile data. This ensures that the feature is not merely a stub but contains functional logic that impacts the output.

The development process adheres to strict CIOS practices. No secrets or mainnet data are used. All testing occurs in a paper or testnet environment. The patch must apply cleanly using git apply, and the CI pipeline must pass all checks. The host gate ensures that the kernel builds successfully and that the new tests execute without errors. This approach guarantees that the volume profile integration is both correct and safe for deployment in future paper trading experiments.
