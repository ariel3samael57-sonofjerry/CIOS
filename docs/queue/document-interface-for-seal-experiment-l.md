# Document Interface For Seal Experiment L

<!-- drafted by the CIOS dev queue (job #4627, model tier large); merged on green CI, reported -->
## Document interface for SEAL experiment logger to journal

The SEAL experiment logger records structured observations from kernel components into the journal subsystem. It draws from the static ring buffer in observe.c and the fixed line array in journal.c. Each entry carries a timestamp, event type, and payload limited to JRN_LINE bytes. The interface exposes two calls: one to append an observation and one to retrieve the next unread line for downstream analysis tools.

Access occurs only through the existing console and procfs paths already present in the kernel tree. No new device nodes or network endpoints are introduced. All operations remain within the freestanding C11 environment used by kernel sources such as evolve.c and claim.c. The logger respects the current 151-line journal implementation and the 59-line observe ring without altering their static structures.

Paper and testnet runs may feed synthetic data from files such as paper_backtest.c or monte_carlo.c into the logger for later review. Retrieval returns plain text lines suitable for external scripts. The design keeps total added code minimal and confined to documented kernel modules.
