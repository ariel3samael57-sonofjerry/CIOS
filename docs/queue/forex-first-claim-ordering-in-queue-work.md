# Forex First Claim Ordering In Queue Work

<!-- drafted by the CIOS dev queue (job #1933, model tier large); merged on green CI, reported -->
## Forex-first claim ordering in queue workers

Queue workers in CIOS apply a structural priority rule during claim selection. Forex jobs receive the highest position among pending work at an equal tier. A job qualifies for the forex flag when its milestone equals FOREX, its title or detail text matches forex, oanda, or scalp in any case, or its storage path begins under forexbot. The claim sort key places this flag before the morder value. Every new forex job submitted via cq receives an morder of negative fifteen. As a result a freshly added forex job is always claimed ahead of any older non-forex job that shares the same tier. All other job categories continue to follow their existing selection order without alteration. No safety-guard logic, PaperGuard checks, or trading paths receive any modification. The change is limited to the ordering step inside the worker claim routine and preserves every prior non-forex behavior.
