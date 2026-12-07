# Seal Draft Units Dimensional Analysis St

<!-- drafted by the CIOS dev queue (job #3426, model tier large); merged on green CI, reported -->
## SEAL: Draft units/dimensional analysis stdlib module spec (ENGRES)

This module provides a minimal freestanding library for tracking physical units and performing dimensional checks during simulation steps. It supports base quantities such as length, mass, time, and current, along with derived units through multiplication and division. All operations remain compile-time where possible and fall back to lightweight runtime assertions only when constants cannot be resolved earlier.

The design targets future stepping engines inside SEAL. It accepts scalar values paired with unit descriptors and rejects mismatched combinations before any arithmetic proceeds. Output values carry updated unit state so that downstream components receive verified results. No floating-point conversions or external data sources are required.

Implementation stays within kernel constraints and uses only existing C11 features already present in the tree. Paper and testnet environments are the sole targets. All paths avoid live execution contexts and require no external credentials or persistent storage beyond the current build.

Fallback model selection follows the ordered chain cios-model, gemini, groq, openrouter, then local when higher tiers are unavailable. The module records unit provenance at each step to support later audit without increasing memory footprint beyond a fixed-size descriptor table.
