# Engres Gap Report Template For Missing S

<!-- drafted by the CIOS dev queue (job #7315, model tier large); merged on green CI, reported -->
## ENGRES: Gap report template for missing simulation primitives

This template guides creation of gap reports for ENGRES dimensional checks when simulation primitives are absent from the kernel tree. Begin by naming the exact missing function or structure and its location in kernel/engres.c. State the required real logic that must replace any stub or comment. Record the failing test name and its output before any edit. Note the host gate result and CI status after the minimal change. Include the unified diff that adds only the necessary implementation and passes all checks. Confirm the update stays within paper or testnet bounds with no live elements. Attach evidence of test failure without the logic and success after the precise patch. Limit the report to verified outcomes from the scheduler and avoid any broader file alterations.
