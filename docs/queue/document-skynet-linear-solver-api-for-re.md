# Document Skynet Linear Solver Api For Re

<!-- drafted by the CIOS dev queue (job #14109, model tier large); merged on green CI, reported -->
## Skynet Linear Solver API for Research Kit

The Skynet linear solver API supplies matrix routines that close the documented gap from the prior matrix application inside the CIOS research kit. All work stays limited to paper and testnet use with no mainnet activity, wallets, keys, or live orders permitted. The solver is reached through cios-model with the ordered fallback of gemini, then groq, then openrouter, and finally local execution. Real solving logic is present in the target rather than stubs or comments. Tests are written so they fail without the solver change and pass after it. Host gate verification and CI both complete with green results. Evidence consists of the test run output and the exact diff that added the solver entry points. The API supports only the documented research operations and records outcomes through existing kernel journal and observation paths.
