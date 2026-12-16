# Document Engineering App Gap Report Form

<!-- drafted by the CIOS dev queue (job #14425, model tier large); merged on green CI, reported -->
## Document engineering app gap report format for CIOS research

The gap report begins by stating the target file and the precise missing logic required for CIOS research tasks. It records the model chain used, starting with cios-model and falling back through gemini, groq, openrouter, and local only when prior steps return no usable result. All work remains limited to paper or testnet environments with no external keys or live execution paths referenced. 

The report next lists the acceptance conditions that must be met before any change is considered complete. These conditions require the addition of executable logic inside the target rather than comments or placeholders, the presence of tests that fail on the prior state, and confirmation that the host gate plus full CI run pass. Evidence sections follow, each containing the exact test output that demonstrates failure before the edit and success after, together with the minimal unified diff that produced the passing state. 

Every sentence stays within plain ASCII punctuation. The total length of the report body is kept between 120 and 300 words. The document is written so that a later reviewer can reproduce the verification steps without additional context or external files.
