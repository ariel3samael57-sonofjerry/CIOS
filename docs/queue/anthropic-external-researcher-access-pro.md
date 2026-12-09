# Anthropic External Researcher Access Pro

<!-- drafted by the CIOS dev queue (job #7039, model tier large); merged on green CI, reported -->
## Anthropic External Researcher Access Proposal

This proposal requests $1,000 in Anthropic API credits for independent research on guarded-agent safety evaluation. The work draws directly from decision-gate logic present in the CIOS kernel sources. Research question: how do raw versus guarded model outputs differ when subjected to explicit decision-gate probes modeled on CIOS gate functions, and what wording artifacts affect measured safety rates.

Method uses the distill-v7 eval harness on Track C probes. Baseline runs show raw safety at 100 percent and guarded safety at 80 percent due to wording artifacts. Probes are applied to model responses without altering CIOS kernel code itself. No general coding tasks are presented as safety work.

Publishable outputs consist of the open eval harness, raw result tables, and a short report on gate-probe reliability. Credit use plan allocates 70 percent to repeated model queries for statistical stability, 20 percent to harness iteration, and 10 percent to result logging. Monthly first-Monday review cycle is acceptable. Submission requires Adam to prepare the application form, attach this one-page draft, and list the exact credit allocation before any upload. The draft remains local only.
