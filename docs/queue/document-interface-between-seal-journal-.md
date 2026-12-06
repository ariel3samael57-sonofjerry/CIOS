# Document Interface Between Seal Journal 

<!-- drafted by the CIOS dev queue (job #2031, model tier large); merged on green CI, reported -->
## Document interface between SEAL journal hook and engineering experiment recorder

The SEAL journal hook records experiment outcomes from the kernel journal implementation into the engineering experiment recorder. Entries capture job kind, success count, failure count, and milestone scores using a fixed line buffer structure. The recorder reads these entries through a sequence-numbered event ring that allows multiple subscribers without altering journal storage.

All activity stays limited to paper and testnet use. No production systems, live orders, or external credentials are involved at any point. The interface requires additive writes only, so new records append without overwriting prior data. Validation relies on test vector checks that confirm format and completeness before any merge.

Model selection for documentation follows the ordered fallback of gemini, groq, openrouter, and local execution when needed. Each log entry remains plain text with ASCII punctuation and avoids any embedded secrets or keys. The contract ensures the recorder can aggregate scheduler scores and kind-specific success rates for later review while preserving the original journal contents unchanged.

<!-- drafted by the CIOS dev queue (job #2740, model tier large); merged on green CI, reported -->
## Interface Between SEAL Journal and Skynet Kernel Hooks

The SEAL journal records kernel events through a fixed-size ring in journal.c. Skynet hooks read these entries via the existing run_one path in claim.c to trigger policy updates. Integration stays limited to test vectors and paper backtests. No live network calls occur. Hooks register at boot through the scheduler in sched.c and pull lines from the journal buffer without altering its contents. Each hook returns a status code that the evolve loop uses to adjust fitness scores in paper_fitness.c. The design keeps all operations additive. Journal writes remain the sole responsibility of kernel components such as observe.c and recover.c. Skynet side logic consumes the data only after CI checks pass. This separation supports the recorded success rate on test_vectors while avoiding any direct mutation of journal state. Future extensions must preserve the 100-450 word limit and plain ASCII format for all new sections.
