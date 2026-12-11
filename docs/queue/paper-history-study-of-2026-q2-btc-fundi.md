# Paper History Study Of 2026 Q2 Btc Fundi

<!-- drafted by the CIOS dev queue (job #7472, model tier large); merged on green CI, reported -->
## Paper history study of 2026-Q2 BTC funding rate reversals

Public data sets from 2026 Q2 record multiple BTC funding rate reversals on testnet venues. The CIOS kernel supplies paper-only modules that load these sequences into memory and apply reversal detection through fixed-point arithmetic. A cios-model instance runs the analysis with an ordered fallback of gemini then groq then openrouter and finally a local path. All steps stay inside the paper environment and produce deterministic outputs for each input window. Kernel components such as the journal and fitness evaluators record intermediate states so that any run can be replayed exactly. Host gate checks confirm that the full test suite passes before results are accepted. Evidence consists of the failing test output prior to the logic addition and the unified diff that inserts the required reversal predicate. The study therefore isolates genuine rate behavior from live market effects while remaining fully reproducible on the target hardware.
