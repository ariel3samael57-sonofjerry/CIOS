# Draft Spec For Seal Hdl Netlist Export T

<!-- drafted by the CIOS dev queue (job #2964, model tier large); merged on green CI, reported -->
## Draft spec for SEAL HDL netlist export to EDA tool

This document defines the export path from SEAL HDL descriptions to standard EDA netlist formats. It addresses the integration gap identified in prior circuit simulator updates by providing a direct, deterministic translation step. All work remains confined to paper or testnet environments with no connection to live systems or external assets.

The flow begins with cios-model invocation using the ordered fallback of gemini, groq, openrouter, and local execution. Each stage validates syntax and topology before handing off to the next. Netlist output targets common interchange formats while preserving hierarchy and port declarations exactly as present in the source HDL.

Implementation follows additive-only changes to existing kernel sources. Validation occurs through existing test vector harnesses rather than new standalone tools. The specification records required metadata fields for traceability and limits total token generation to the minimum needed for a complete, self-contained description. No additional runtime dependencies are introduced beyond those already present in the freestanding C11 kernel tree.
