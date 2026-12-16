# Draft Spec For Skynet Fixed Point Numeri

<!-- drafted by the CIOS dev queue (job #14141, model tier large); merged on green CI, reported -->
## Draft spec for Skynet fixed-point numeric type

Skynet fixed-point numeric support supplies deterministic arithmetic for simulation stepping inside the CIOS kernel. The type uses a 32-bit signed integer with an implicit 16-bit fractional part to avoid floating-point variance across runs. All operations remain confined to paper or testnet contexts with no external network calls or asset movement. Implementation targets kernel/skynet_fp.c and related fitness modules so that regime detection, drawdown checks, and walk-forward logic produce identical results on repeated executions. 

The design requires concrete functions for addition, multiplication, comparison, and conversion that execute without stubs or conditional comments. Tests must demonstrate failure before the change and pass after, with host gate verification and full CI status green. Evidence consists of captured test output plus the exact diff that introduced the logic. Fallback model selection follows the documented chain only when generating supporting material. The numeric type integrates directly with existing evolve and paper fitness paths to enforce reproducible stepping without altering any live execution surfaces.
