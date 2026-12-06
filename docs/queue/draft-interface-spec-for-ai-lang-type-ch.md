# Draft Interface Spec For Ai Lang Type Ch

<!-- drafted by the CIOS dev queue (job #2456, model tier tiny); merged on green CI, reported -->
## Draft interface spec for AI lang type-checker with units extension

This research document describes a planned interface for type checking within the AI language, extended to support units of measurement. The checker performs static validation of expressions while propagating dimensional information to detect mismatches such as length added to time. Core operations include inference of base types, attachment of unit annotations, and reporting of conflicts at call sites. The interface exposes entry points for context initialization, expression submission, and result retrieval, all designed for freestanding kernel use. 

Fallback selection begins with the cios-model, then proceeds through gemini, groq, openrouter, and local execution only when prior stages are unavailable. Every step records outcomes without altering persistent storage. The design follows additive-only updates and avoids any live deployment paths. Word counts and punctuation remain plain to ensure direct application of review processes. Total scope stays within documented kernel limits for heap and stack usage.
