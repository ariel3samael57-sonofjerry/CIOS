# Write Gap Report Template For Missing Un

<!-- drafted by the CIOS dev queue (job #12096, model tier large); merged on green CI, reported -->
## Write gap report template for missing units support in Skynet

The gap report opens by naming the precise missing unit conversion and validation logic inside Skynet components. It records every affected call site and the exact failure mode observed during paper-only execution. Required additions are described as concrete functions that perform scaling, bounds checks, and error returns without stubs or comments alone. Test vectors that currently fail are enumerated with their input values and expected outputs. Model selection follows the ordered fallback of gemini, groq, openrouter, then local. Acceptance criteria demand that the implemented logic makes those tests pass, that host gate and CI both report green, and that evidence consists of the failing test output before the change plus the passing output after. All activity stays restricted to paper or testnet environments. The report closes with a concise statement of the measured coverage increase and the single diff that supplies the real logic.
