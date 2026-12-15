# Document Numeric Literal Precision Rules

<!-- drafted by the CIOS dev queue (job #12299, model tier large); merged on green CI, reported -->
## Document numeric literal precision rules for AI lang

Numeric literal precision rules form a core part of the AI lang language capability spec in CIOS version 0.99.0. All literals must declare explicit width and signedness at definition time to prevent implicit promotion during fixed-point arithmetic. Integer constants use a trailing type suffix that matches the target register size on the active architecture. Floating-point values require a precision tag that selects between single and double formats before any constant folding occurs. 

The rules enforce that every literal in an expression carries its own scale factor so that overflow checks remain deterministic across test vectors. When a literal appears in a regime filter or fitness calculation the scale must match the surrounding series to avoid silent truncation. Validation occurs through host gate checks that compare computed results against pre-recorded paper outputs. 

Fallback model selection proceeds through cios-model then gemini, groq, openrouter and finally local execution only when prior stages report mismatch. All evaluation stays within paper or testnet boundaries. Real logic must reside in the target module so that tests fail without the precision declarations. Evidence consists of passing test output together with the minimal diff that introduces the declarations.
