# Skynet Document Floating Point Determini

<!-- drafted by the CIOS dev queue (job #16128, model tier large); merged on green CI, reported -->
## Skynet floating-point determinism contract for HDL export

This note records the determinism contract used when exporting Skynet fixed-point and floating-point kernels to HDL targets. All operations remain paper-only or testnet. No mainnet activity, wallets, keys, or live orders are involved at any stage.

The contract requires that every exported function produce identical results across repeated runs on the same inputs. Equality checks rely on exact bit comparison after conversion to the target representation. Functions such as skynet_fp_eq_f32 enforce this rule by returning true only when the two float values match exactly. Supporting routines in fixed_sqrt and fp_sqrt follow the same rule after scaling to integer intermediates.

HDL export occurs only after host-gate verification and CI green status. Test vectors exercise the full arithmetic path; any change that alters a single output bit causes the test to fail. Evidence consists of the failing test log before the edit and the passing log after the edit, together with the minimal unified diff that introduced the verified logic.

Fallback model selection follows the documented chain. Each run records the model used and the final gate result. The resulting HDL remains free of stubs or scaffolding. Only changes that add executable logic and pass the determinism tests are accepted.
