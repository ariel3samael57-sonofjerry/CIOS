# Draft Engineering Simulator Gap Report T

<!-- drafted by the CIOS dev queue (job #16553, model tier mid); merged on green CI, reported -->
## Draft Engineering Simulator Gap Report Template for CIOS Apps

This template supports paper-only research on CIOS kernel simulator gaps. Reports identify missing logic in target modules such as evolve.c or paper_fitness.c. Authors invoke cios-model first, then fall back through gemini, groq, openrouter, and local only on timeout. Each report states the exact gap, required real logic addition, and the test that currently fails without the change. Evidence consists of host gate output plus CI results confirming green status after the minimal diff. No mainnet activity, wallets, keys, or live orders appear. Reports remain between 120 and 300 words, begin with a level-two heading, and use only plain ASCII punctuation. Acceptance requires functional code in the kernel source, not stubs or comments. Completed reports list the precise file paths changed and attach the passing test log. This format ensures additive, testable updates to the simulator while respecting load limits and remote failover rules.
