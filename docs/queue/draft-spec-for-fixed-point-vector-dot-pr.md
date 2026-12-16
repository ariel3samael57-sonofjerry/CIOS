# Draft Spec For Fixed Point Vector Dot Pr

<!-- drafted by the CIOS dev queue (job #14353, model tier large); merged on green CI, reported -->
## Draft spec for fixed-point vector dot product in SEAL naming numerics research doc

This document outlines a minimal fixed-point vector dot product routine for SEAL numeric kernels. The routine accepts two int32 arrays and a shared scale factor, returning a single int64 result scaled to preserve precision without floating point. Naming follows existing CIOS patterns: prefix cios_fp_, suffix _dot for the operation, and explicit scale parameter to avoid hidden constants. All arithmetic stays within 64-bit intermediates to bound overflow on vectors up to length 256. 

The implementation targets kernel/evolve.c and related fitness modules where fixed-point already appears. Acceptance requires the function body to contain the full multiply-accumulate loop plus documented scale handling. A unit test must exercise the routine on known vectors and fail when the logic is absent. Changes remain paper-only and testnet scoped. Host gate plus CI must pass with evidence of test output and an applying unified diff. The spec avoids any live deployment paths or external keys.
