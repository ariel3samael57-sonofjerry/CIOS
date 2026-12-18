# Document Gap Report Template For Enginee

<!-- drafted by the CIOS dev queue (job #1665, model tier mid); merged on green CI, reported -->
## Document Gap Report Template for Engineering Apps in CIOS Languages

**Objective:** Standardize the process of closing missing feature reports from simulators in CIOS languages.

**Template:**

---

### Feature Request Summary

- **Feature Name:** [Insert Feature Name]
- **Requested By:** [Insert Engineer's Name]
- **Date Submitted:** [Insert Date]

### Simulator Environment

- **Simulator Type:** [Paper Trading / Testnet]
- **CIOS Version:** [Insert CIOS Version Number]
- **Language:** [Insert Language Used]

### Description of the Issue

[Provide a detailed description of the issue encountered in the simulator.]

### Steps to Reproduce

1. [Step 1]
2. [Step 2]
3. [Step 3]

### Expected Behavior

[Describe what should happen according to the feature request.]

### Actual Behavior

[Describe what actually happened when following the steps to reproduce.]

### Proposed Solution

[Propose a solution or workaround if applicable.]

### Closure Status

- **Closed by:** [Insert Engineer's Name]
- **Date Closed:** [Insert Date]
- **Resolution:** [Briefly describe how the issue was resolved.]

### Notes

[Add any additional notes or comments here.]

---

This template ensures that all necessary details are captured and standardized, facilitating efficient resolution of missing feature reports in CIOS languages.

<!-- drafted by the CIOS dev queue (job #5839, model tier large); merged on green CI, reported -->
## Document Gap Report Template for Engineering Apps in CIOS Langs

This template directs engineers to locate and record missing documentation for freestanding C11 kernel modules. It applies only to paper or testnet research and excludes any mainnet activity or live credentials. Reports begin by naming the target module from the kernel sources, stating its line count, and listing core functions such as acpi_power_off, virtio_blk_dev, or console_write. Each gap entry notes the absent description, required usage constraints, and cross references to related files including heap.c, vfs.c, and sched.c. Model queries follow the fixed chain of cios-model first, then gemini, groq, openrouter, and local fallback. Entries remain limited to verified facts drawn from the source tree and avoid any invented symbols or paths. Completed reports are added as new files only and must pass CI checks before merge. The format keeps total length between 120 and 300 words, uses plain sentences, and supports additive refinement of engineering documentation.

<!-- drafted by the CIOS dev queue (job #15918, model tier large); merged on green CI, reported -->
## Document Gap Report Template for Engineering Apps (ENGRES)
This template guides engineering applications in reporting missing language features within the CIOS kernel. All activity remains restricted to paper or testnet environments. No mainnet deployments, real wallets, keys, secrets, or live trading occur at any stage. Reports must specify use of the cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution when needed. 

A valid submission requires real logic implemented in the target file. Stubs, comment-only changes, or scaffolding are not accepted. Tests must fail without the proposed change and pass after it. The host gate and full CI must both report green status. Evidence consists of captured test output plus the exact unified diff that produced the result. 

Submitters describe the gap, the required feature, the failing test case, and the measured improvement in plain text. Each report stays between one hundred twenty and three hundred words, begins with a level-two heading, and uses only ASCII punctuation. The template enforces additive changes only and requires verification that the patch applies cleanly before acceptance.
