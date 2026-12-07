# Write Gap Report Template For Cios Engin

<!-- drafted by the CIOS dev queue (job #3099, model tier large); merged on green CI, reported -->
## Write gap report template for CIOS engineering apps

This research tooling document supports the ENGRES workflow for CIOS engineering applications. It guides creation of gap reports that identify missing coverage across kernel sources in version 0.99.0. Reports focus on areas such as driver completeness, memory management, networking stacks, and filesystem implementations listed in the source tree. All analysis remains restricted to paper or testnet environments with no mainnet activity, real wallets, keys, or live operations permitted.

The template requires use of the cios-model through a fallback chain that begins with gemini, proceeds to groq, then openrouter, and ends with local execution when prior options are unavailable. Each report must open with a clear heading, remain between 120 and 300 words, employ plain ASCII punctuation, and contain no code fences. Content stays factual and concise while shaping plans around established development practices that favor minimal diffs, green CI merges, and additive changes only.

Gap reports list specific source files examined, note observed shortfalls in functionality or testing, and propose targeted next steps without introducing secrets or external dependencies. They prioritize mid-remote tooling paths over rushed local alternatives when prior outputs indicate quality shortfalls. This structure ensures consistent, reusable documentation that advances CIOS kernel refinement in controlled settings.
