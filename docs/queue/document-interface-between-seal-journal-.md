# Document Interface Between Seal Journal 

<!-- drafted by the CIOS dev queue (job #2031, model tier large); merged on green CI, reported -->
## Document interface between SEAL journal hook and engineering experiment recorder

The SEAL journal hook records experiment outcomes from the kernel journal implementation into the engineering experiment recorder. Entries capture job kind, success count, failure count, and milestone scores using a fixed line buffer structure. The recorder reads these entries through a sequence-numbered event ring that allows multiple subscribers without altering journal storage.

All activity stays limited to paper and testnet use. No production systems, live orders, or external credentials are involved at any point. The interface requires additive writes only, so new records append without overwriting prior data. Validation relies on test vector checks that confirm format and completeness before any merge.

Model selection for documentation follows the ordered fallback of gemini, groq, openrouter, and local execution when needed. Each log entry remains plain text with ASCII punctuation and avoids any embedded secrets or keys. The contract ensures the recorder can aggregate scheduler scores and kind-specific success rates for later review while preserving the original journal contents unchanged.
