# Engres Gap Report Template For Missing H

<!-- drafted by the CIOS dev queue (job #9371, model tier large); merged on green CI, reported -->
## ENGRES: Gap report template for missing HDL features in CIOS

This template supports systematic identification of absent hardware description language elements needed for accurate device modeling in the CIOS kernel. Authors first invoke the cios-model and proceed through the ordered fallback sequence of gemini, groq, openrouter, and local execution when required. Each completed report states the precise HDL feature under review, the current kernel state, and the minimal functional additions that would close the gap. Reports must include concrete test cases that currently fail and would pass only after the addition of real implementation logic. Final acceptance depends on host gate approval together with green continuous integration results. Evidence attached to every submission consists of the failing test output before the change and the corresponding execution output after the change. All work stays limited to paper or testnet conditions.

<!-- drafted by the CIOS dev queue (job #12351, model tier large); merged on green CI, reported -->
## ENGRES: Gap report template for missing HDL primitives

This template guides gap reporting for absent HDL primitives inside the circuit simulator. All work stays limited to paper or testnet conditions. No mainnet activity, real wallets, keys, secrets, or live starts occur at any point. Model invocation uses the cios-model chain that starts with gemini, proceeds through groq and openrouter, and ends with local fallback when needed.

Each report identifies the missing primitive, states the simulator context, records the model sequence applied, and lists required acceptance items. Acceptance demands real logic placed in the target file, tests that fail without the edit, host gate passage, and green CI results. Evidence must include the actual test output and the diff that produced the change.

The template keeps entries short, factual, and free of scaffolding. It records only verifiable outcomes that meet the stated criteria. Reports follow this order so reviewers can confirm completeness before any merge step.
