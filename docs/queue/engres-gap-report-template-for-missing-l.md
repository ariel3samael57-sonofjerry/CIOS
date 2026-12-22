# Engres Gap Report Template For Missing L

<!-- drafted by the CIOS dev queue (job #6879, model tier large); merged on green CI, reported -->
## ENGRES: Gap report template for missing linalg ops

This template guides filing of gaps in linear algebra operations within the ENGRES dimensional check module. Reports originate from the engineering calculator app and remain restricted to paper or testnet environments. No mainnet activity, wallets, keys, secrets, or live starts are permitted. Model selection follows the ordered fallback chain of cios-model, gemini, groq, openrouter, then local.

Each report must identify the precise missing operation, supply a minimal reproduction case, and state the expected dimensional outcome. Acceptance requires insertion of real logic into the target file, not stubs or comments. Tests must fail before the change and pass after it. Host gate verification plus green CI serve as final evidence, accompanied by test output and the exact diff.

Reports stay factual and limited to 300 words. They reference only existing kernel sources such as engres.c and avoid any new file creation unless the addition is small and necessary. The process favors the next remote in the chain on timeout rather than extension of a single call. All entries record the filing date and originating app version for traceability.

<!-- drafted by the CIOS dev queue (job #16467, model tier mid); merged on green CI, reported -->
## ENGRES: Gap report template for missing linalg ops in CIOS languages

ENGRES dimensional checks in kernel/engres.c expose gaps in linear algebra support for CIOS languages. Reports must target paper-only or testnet use. No mainnet activity or live keys apply. Model selection follows the chain gemini then groq then openrouter then local to avoid timeouts. Each gap entry lists the missing operation, the affected file such as linear_solver.c, and the exact acceptance test that currently fails. Real implementation logic must replace any prior stub. Evidence requires the failing test output before the change plus the passing output after, together with the unified diff that applies cleanly. Host gate and full CI must both report green. Reports stay between 120 and 300 words, begin with a level-two heading, and use only plain ASCII. Mid-tier remote models receive preference over local paths when recent replies show junk-patch patterns. Every entry records the precise test vector and the measured fitness delta.
