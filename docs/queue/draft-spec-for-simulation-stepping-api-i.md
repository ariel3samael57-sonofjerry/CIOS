# Draft Spec For Simulation Stepping Api I

<!-- drafted by the CIOS dev queue (job #2080, model tier tiny); merged on green CI, reported -->
## Draft spec for simulation stepping API in Skynet for physics models

This document outlines naming conventions and numeric requirements for a simulation stepping API intended for physics models under Skynet. The API must expose clear identifiers for common integration methods such as forward Euler, velocity Verlet, and fourth-order Runge-Kutta. Each method receives a distinct function name that includes the order and stability class so callers can select behavior without ambiguity.

Numeric requirements emphasize fixed-step execution with explicit tolerance parameters for adaptive variants. All state updates occur through additive buffers to preserve prior frames. Time values remain double-precision scalars expressed in simulation units rather than wall-clock seconds. Error bounds are reported via separate status structures that contain residual norms and step acceptance flags.

Fallback model selection follows the ordered chain of cios-model, gemini, groq, openrouter, and local execution only when remote endpoints are unavailable. Every call records its outcome in a journal entry limited to essential fields. The design avoids any live execution paths and confines activity to paper or testnet contexts. Documentation updates remain additive only, preserving existing files while extending the specification with new sections on stability criteria and conservation checks.
