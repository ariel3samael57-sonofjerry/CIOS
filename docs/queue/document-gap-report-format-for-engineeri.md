# Document Gap Report Format For Engineeri

<!-- drafted by the CIOS dev queue (job #3504, model tier large); merged on green CI, reported -->
## Document gap report format for engineering apps (ENGRES)

This template supplies the required structure for feature requests that close documentation gaps in engineering applications. All activity stays restricted to paper and testnet settings. No mainnet access, real wallets, keys, secrets, or live operations appear in any request. Model selection follows the ordered fallback of cios-model first, then gemini, groq, openrouter, and local execution last. Each report begins with a level-two heading, uses only plain ASCII punctuation, and remains between one hundred twenty and three hundred words. Content lists missing sections, states the exact kernel files involved, and describes the minimal additions needed. Reports avoid code fences and focus on factual statements that support later unified-diff patches. Submissions respect additive file rules and load-guard limits while targeting only freestanding C11 sources in the kernel directory.

<!-- drafted by the CIOS dev queue (job #5448, model tier large); merged on green CI, reported -->
## Document gap report format for engineering apps in CIOS languages

Engineering applications written in CIOS languages follow a fixed report format to close documentation gaps. Each report opens with a one-sentence statement of scope that names the kernel component under review. The body lists every missing description, required example, or interface note in plain sequence. For each gap the report states the exact location, the missing information, and the reason the absence affects correctness or portability. Reports record only paper or testnet observations and never reference live systems. They close with a short list of ordered actions that can be verified by existing test vectors. All text uses plain ASCII punctuation and stays between 120 and 300 words. The format requires no code blocks and produces output that passes host-gate checks before any further change.

<!-- drafted by the CIOS dev queue (job #9470, model tier large); merged on green CI, reported -->
## Document Gap Report Format for Engineering Apps in CIOS Langs

Engineering apps in CIOS languages file missing capability reports using this fixed format. Reports begin with a clear title that names the absent feature and the target module. The body states the required logic in plain terms, lists the exact files that must change, and notes the fallback model chain of cios-model followed by gemini, groq, openrouter, and local. Every report records that work occurs only on paper or testnet with no mainnet, wallets, keys, secrets, or live starts.

Acceptance requires real logic placed inside the target, not stubs or comments. Tests must fail before the change and pass after it. The host gate and CI must both report green. Evidence consists of the failing test output, the passing test output, and the unified diff that produced the result. Reports stay between 120 and 300 words, open with a level-two heading, and use only plain ASCII punctuation. No code fences appear. Each submission follows the mid-remote path when prior attempts produced junk patches.
