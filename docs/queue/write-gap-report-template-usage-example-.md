# Write Gap Report Template Usage Example 

<!-- drafted by the CIOS dev queue (job #7539, model tier large); merged on green CI, reported -->
## Write gap report template usage example in Skynet

Skynet gap reports document missing coverage in kernel components during paper-only engineering cycles. The template begins with a heading that names the target file and the observed shortfall. It then lists required real logic additions, such as functional entry points in kernel/queue_monitor.c that update sequence counters without stubs. 

The workflow invokes cios-model first through gemini, then groq, then openrouter, and finally local fallback when needed. Each step records the model response and the resulting unified diff. Acceptance requires that tests fail on the prior tree and pass after the change, followed by host gate verification and full CI success. Evidence consists of captured test output plus the exact diff that introduced the logic.

Reports remain between 120 and 300 words, use plain punctuation, and contain no code fences. They reference only testnet or paper artifacts. When a prior reply produced a junk patch, the next attempt selects a mid remote path to ensure the diff applies cleanly and the host gate passes before any wider change is considered. This produces traceable, minimal updates that satisfy the documented acceptance criteria.
