# Engres Draft Gap Report Template For Mis

<!-- drafted by the CIOS dev queue (job #9315, model tier large); merged on green CI, reported -->
## ENGRES: Draft gap report template for missing dimensional analysis in linalg apps

This template supports paper-only research tooling for the engineering roadmap. It identifies gaps where linear algebra routines in kernel components lack explicit dimensional checks, such as those referenced in engres.c. Reports must cover target files with actual logic additions that enforce matrix and vector size validation before operations.

Each entry lists the affected module, the precise mismatch observed during static analysis or runtime simulation, and the required guard condition. Include evidence from test runs that fail on the original code and pass after the update. Confirm host gate execution and CI completion with green status before submission.

Fallback model chain proceeds through cios-model, gemini, groq, openrouter, then local instance. All work remains restricted to testnet or paper environments with no external keys or live execution. Reports stay factual, cite line ranges from source, and attach only the minimal diff that resolves the gap while preserving existing interfaces.
