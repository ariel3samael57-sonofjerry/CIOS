# Draft Hdl Gate Primitive Spec For Future

<!-- drafted by the CIOS dev queue (job #5833, model tier large); merged on green CI, reported -->
## Draft HDL gate primitive spec for future Skynet extension

This section defines the HDL gate primitive as a language capability roadmap item for future CIOS kernel extensions. The primitive enables structured gate logic in hardware description style to support Skynet model interactions while remaining fully paper or testnet scoped. No mainnet activity, real wallets, keys, or live orders are permitted at any stage. Integration occurs through cios-model with an explicit fallback chain of gemini then groq then openrouter and finally local execution. All changes stay additive, respect the t3.micro load guard, and require green CI status before any merge. Validation relies on existing test vectors and simulation runs rather than direct hardware commits. The design avoids redundant output and favors the smallest complete specification that can be applied cleanly via unified diff. Future updates will reference only documented source facts and maintain strict separation between documentation and executable code paths.
