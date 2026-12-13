# Engres Gap Report Template For Missing H

<!-- drafted by the CIOS dev queue (job #9371, model tier large); merged on green CI, reported -->
## ENGRES: Gap report template for missing HDL features in CIOS

This template supports systematic identification of absent hardware description language elements needed for accurate device modeling in the CIOS kernel. Authors first invoke the cios-model and proceed through the ordered fallback sequence of gemini, groq, openrouter, and local execution when required. Each completed report states the precise HDL feature under review, the current kernel state, and the minimal functional additions that would close the gap. Reports must include concrete test cases that currently fail and would pass only after the addition of real implementation logic. Final acceptance depends on host gate approval together with green continuous integration results. Evidence attached to every submission consists of the failing test output before the change and the corresponding execution output after the change. All work stays limited to paper or testnet conditions.
