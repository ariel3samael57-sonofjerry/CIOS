# Write Gap Report Template Usage Example 

<!-- drafted by the CIOS dev queue (job #7539, model tier large); merged on green CI, reported -->
## Write gap report template usage example in Skynet

Skynet gap reports document missing coverage in kernel components during paper-only engineering cycles. The template begins with a heading that names the target file and the observed shortfall. It then lists required real logic additions, such as functional entry points in kernel/queue_monitor.c that update sequence counters without stubs. 

The workflow invokes cios-model first through gemini, then groq, then openrouter, and finally local fallback when needed. Each step records the model response and the resulting unified diff. Acceptance requires that tests fail on the prior tree and pass after the change, followed by host gate verification and full CI success. Evidence consists of captured test output plus the exact diff that introduced the logic.

Reports remain between 120 and 300 words, use plain punctuation, and contain no code fences. They reference only testnet or paper artifacts. When a prior reply produced a junk patch, the next attempt selects a mid remote path to ensure the diff applies cleanly and the host gate passes before any wider change is considered. This produces traceable, minimal updates that satisfy the documented acceptance criteria.

<!-- drafted by the CIOS dev queue (job #12940, model tier large); merged on green CI, reported -->
## Write gap report template usage example from ODE app

This section demonstrates gap report template usage from the ODE app to close an engineering gap report loop for CIOS version 0.99.0. The process stays restricted to paper and testnet environments with no mainnet activity, real wallets, keys, secrets, or live starts. Cios-model runs first with the fallback chain of gemini, then groq, then openrouter, then local. 

The example targets a real logic addition in kernel/queue_monitor.c that passes host gate checks and CI green status. Tests fail without the change and succeed after it. Evidence consists of captured test output plus the exact unified diff that applies cleanly via git apply. 

The workflow begins by loading the template in ODE, populating fields with observed failures from the 198 logged job outcomes, then generating the minimal patch. Only additive Drive updates occur. The resulting report confirms acceptance criteria through direct test runs on t3.micro hardware without concurrent inference loads. This produces a complete, recountable record that advances the scheduler scores for kind test_vectors and related milestones.

<!-- drafted by the CIOS dev queue (job #13112, model tier large); merged on green CI, reported -->
## Gap Report Template Usage Example for HDL Features

This section shows how to apply the gap report template when documenting HDL feature gaps in the CIOS kernel research workflow. Begin by loading the template through the cios-model interface with the specified fallback chain of gemini followed by groq, openrouter, and local execution. Populate the report fields with observed differences between current kernel modules and target HDL extensions, limiting all references to paper or testnet environments.

Record each gap entry with precise metrics such as line counts from source files like kernel/heap.c or kernel/vmm.c and note required logic additions that pass host gate checks. Include evidence sections that cite failing test runs before the update and successful outcomes after, confirming CI remains green. Focus entries on concrete HDL integration points such as register mapping or timing verification without introducing live deployment steps.

Review the completed report for completeness by verifying that every listed item contains real functional changes rather than placeholders. Store the final document in the additive drive location and confirm word count stays within the required range using plain punctuation throughout. This produces a usable record for subsequent analysis cycles.
