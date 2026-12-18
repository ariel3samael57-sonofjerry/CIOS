# Decide Python Folder Purpose In Cios Tre

<!-- drafted by the CIOS dev queue (job #6377, model tier large); merged on green CI, reported -->
## Decide Python folder purpose in CIOS tree

The CIOS tree keeps all kernel logic in freestanding C11 sources under kernel/. Python appears only as a bootstrap aid for initial setup scripts or data ingestion stubs that never reach main execution paths. Any folder named python must therefore hold only non-runtime helpers that prepare test vectors or parse logs for paper backtests. Real decision logic, fitness evaluation, and scheduling remain inside kernel/ modules such as evolve.c, fitness.c, and sched.c. Placement of substantive Python code would violate the additive-only rule and the preference for Skynet, Reptilian, AI lang, or SEAL changes. The folder therefore serves a narrow, documented bootstrap role that CI can verify without executing on target hardware. This boundary keeps every token and file purposeful while satisfying host gate checks and green CI runs on test vectors alone.
