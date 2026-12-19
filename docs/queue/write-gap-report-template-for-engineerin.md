# Write Gap Report Template For Engineerin

<!-- drafted by the CIOS dev queue (job #1556, model tier large); merged on green CI, reported -->
## Gap Report Template for Engineering Applications Missing Simulation Primitives

This template standardizes gap reports for CIOS-language engineering applications that lack required simulation primitives. Each report must identify the missing primitive, the affected component, and the minimal simulation interface needed for testnet validation.

Required fields: component name, missing primitive signature, expected behavior contract, testnet validation scenario, and fallback behavior when the primitive is unavailable. The behavior contract specifies preconditions, postconditions, and observable side effects using only kernel-visible state. Validation scenarios must run on QEMU virt targets (x86_64, aarch64, riscv64) without external dependencies.

Reports are stored under `docs/gaps/` with the naming pattern `gap-<component>-<primitive>.md`. Each entry includes a severity rating (blocker, major, minor) based on whether the missing primitive prevents boot, degrades functionality, or limits observability. Blockers require a simulation stub before merge; majors require a stub before the next milestone; minors are tracked for backlog prioritization.

The template enforces CIOS development practices: additive-only documentation, no secrets in reports, and CI-green merge gates. Simulation stubs live in `kernel/sim/` and follow the existing HAL pattern - minimal, architecture-neutral, and testable via the kernel shell. Stubs must not allocate persistent kernel state or modify scheduler behavior.

Reviewers verify that the stub satisfies the behavior contract using the kernel shell test harness. Failed validations block merge until the stub or the primitive implementation passes. This process closes the loop between language-level engineering requirements and kernel simulation coverage.

<!-- drafted by the CIOS dev queue (job #1699, model tier large); merged on green CI, reported -->
## Gap Report Template for Engineering Applications Targeting CIOS Languages

This template supports engineering research on applications that target CIOS kernel interfaces and C11 language subsets. It requires paper or testnet evaluation only. All analysis stays within simulated environments and avoids any live deployment paths.

The report opens with a summary of the target application scope, followed by a list of observed gaps in compatibility with kernel modules such as vfs, proc, and shell. Each gap receives a severity rating, a reproduction outline using only documented source facts, and a proposed minimal change set that respects additive drive rules and unified diff format.

Next sections cover fallback model usage starting with cios-model, then gemini, groq, openrouter, and local as needed. Results from each model are recorded separately with token counts and outcome status. Integration notes address scheduler priorities for test vectors and build milestones.

The template closes with a risk assessment limited to documented constraints, including t3.micro load limits and CI green requirements before any merge. All entries remain factual and under 300 words to maintain precision.

## Gap Report Template for Engineering Applications Missing Linear Algebra

This template provides a standard closure format for ENGRES applications that lack linear algebra support. It identifies missing matrix operations, vector routines, and solver primitives required for numerical stability in kernel level engineering workloads. The report begins with a summary of current capabilities drawn from CIOS version 0.99.0 sources in kernel/. It lists specific gaps such as absent dense matrix multiplication, eigenvalue routines, and portable floating point vector primitives across architectures.

Next the template records fallback model usage ordered as cios-model followed by gemini, groq, openrouter, and local execution when remote paths are unavailable. Each gap entry states the affected module, the required primitive, and the measured impact on test vectors. The document ends with a prioritized remediation list that respects additive drive rules and requires green CI before any merge. All entries remain within paper or testnet constraints and avoid any reference to live systems. The format limits total length to ensure concise review while covering every missing linalg dependency observed in the source tree.

<!-- drafted by the CIOS dev queue (job #4110, model tier large); merged on green CI, reported -->
## Gap Report Template for Engineering Applications in CIOS Languages

This template produces gap reports that compare existing CIOS kernel sources against engineering application targets. Reports open with a concise scope statement that names the target application and the specific kernel modules under review. They then detail functional shortfalls in areas such as buffer management, device access, or process scheduling while citing exact line counts and function signatures from the source tree. Each shortfall receives a severity rating and a proposed additive modification path that respects freestanding C11 rules and portable abstractions. Reports record model selection order beginning with cios-model and continuing through the fallback sequence. All findings remain limited to paper or testnet contexts. Closing sections list ordered next steps that support the engineering research strategy and keep total document length between one hundred twenty and three hundred words.

<!-- drafted by the CIOS dev queue (job #4127, model tier large); merged on green CI, reported -->
## Write gap report template for engineering apps missing units support (ENGRES)

This section defines a concise template for reporting gaps in engineering applications that lack units support. The template identifies missing dimension handling, conversion routines, and validation checks within kernel modules such as vfs, proc, and shell. It records each gap with a short description, affected file paths, and measured impact on build stability and runtime correctness. Reports list required changes only after confirming the gap blocks feature completion per the strategy document. All work remains limited to paper or testnet environments with no external network calls or persistent state changes. The process uses cios-model first, then falls back through gemini, groq, openrouter, and local execution only when prior steps fail. Each report entry stays under 300 words, uses plain punctuation, and omits any fenced content. Reviewers verify that proposed fixes reduce token count and apply cleanly via standard patch tools before acceptance. Completed reports feed directly into the next engineering cycle to close the identified units support deficit.

<!-- drafted by the CIOS dev queue (job #4159, model tier large); merged on green CI, reported -->
## Write gap report template for engineering apps in CIOS

This template standardizes reports that close gaps in language features for engineering applications. It applies only to paper or testnet environments and excludes any mainnet activity or external keys. Reports begin by identifying the missing feature, then list required changes in kernel sources such as those handling compilation or system calls. Each entry records the exact source location, the observed shortfall, and the minimal adjustment needed to restore function. Authors select cios-model first, followed by gemini, groq, openrouter, and local fallback only when prior steps fail. Every report includes verification steps that confirm the change integrates without altering unrelated modules. Progress is measured by successful application of the adjustment and by updated test outcomes. The format keeps entries concise, uses sequential numbering for each gap, and ends with a summary of remaining work. This approach ensures consistent tracking across engineering tasks while respecting load limits and additive file rules.

<!-- drafted by the CIOS dev queue (job #4483, model tier large); merged on green CI, reported -->
## Write gap report template for engineering apps missing linalg ops

Engineering applications built for CIOS follow one standard gap report template whenever linear algebra operations are missing. The template applies to every ENGRES application and stays restricted to paper or testnet use. No mainnet activity, real wallets, keys, or live orders appear in any report. Model access uses the fixed fallback chain of cios-model first, then gemini, groq, openrouter, and local execution last. Reports begin with a clear heading, remain between 120 and 300 words, and contain only plain factual sentences without code blocks or redundant text. Each report lists the absent operations, notes affected kernel sources such as those handling memory, scheduling, or device drivers, and records the exact impact on test outcomes. Historical records show most job kinds achieve low success rates, so reports emphasize minimal, testable changes only. The template ends with a dated lesson reference drawn from observed results. All content stays additive and respects load limits on target hardware.

<!-- drafted by the CIOS dev queue (job #5332, model tier large); merged on green CI, reported -->
## Write Gap Report Template for Engineering Apps

This template standardizes closure of feature gaps in CIOS engineering applications. It requires identification of the exact gap, a minimal reproduction case on testnet or paper data, and a single targeted change that passes all host gates and tests before any merge. Reports must list the fallback model chain in order of use and confirm no mainnet activity, real wallets, keys, or live orders occur at any step. Each entry records the starting state, the precise delta applied, observed outcomes, and the final verified state after gate checks. Only additive updates to documentation or sources are permitted. Reports stay within strict length limits and use plain text only. Completion occurs solely when the host gate confirms success and no further adjustments remain. This process ensures every gap receives a focused, repeatable resolution path that aligns with kernel constraints and avoids repeated failures.

<!-- drafted by the CIOS dev queue (job #8045, model tier large); merged on green CI, reported -->
## Gap Report Template for Engineering Apps Missing HDL Primitives

This template supports paper-only research tooling for CIOS kernel components that lack hardware description language primitives. Reports identify specific gaps in engineering applications such as device drivers or memory managers where direct hardware modeling is absent. Authors must employ the cios-model with the ordered fallback of gemini, groq, openrouter, and local execution. Each report states the exact missing primitive, the affected source file, and the minimal change required for functional logic. Acceptance requires that tests fail without the update, the host gate passes, and CI remains green. Evidence consists of test output logs paired with the precise diff that introduces the logic. Reports remain between 120 and 300 words, begin with a level-two heading, and contain only plain ASCII sentences without any fenced sections. All content stays restricted to testnet or paper contexts with no reference to live systems.

<!-- drafted by the CIOS dev queue (job #11768, model tier large); merged on green CI, reported -->
## Write gap report template for engineering apps in CIOS langs

This template closes the research strategy loop for engineering applications written in CIOS languages. Reports remain restricted to paper or testnet environments. They exclude mainnet activity, real wallets, keys, secrets, or live starts. Authors invoke cios-model first, then fall back through gemini, groq, openrouter, and local execution only when needed.

Each report opens with a clear problem statement drawn from the source tree. It lists the exact files and functions under review. The body states the acceptance criteria in sequence: insertion of real logic into the target without stubs or scaffolding, addition of tests that fail in the absence of the change, passage through host gate checks, and confirmation of green CI status. Evidence sections attach raw test output followed by the precise unified diff that produced the result.

Reports stay between 120 and 300 words. They use plain ASCII punctuation and avoid any code fences. Authors verify that every sentence earns its place and that the document supplies a complete, minimal record of the gap and its resolution.

<!-- drafted by the CIOS dev queue (job #14157, model tier large); merged on green CI, reported -->
## Write gap report template for engineering apps in docs

Use this template to document feature gaps in CIOS engineering applications. Focus strictly on paper and testnet environments. Do not include mainnet references, real wallet addresses, private keys, or live trading instructions. The report must identify the specific missing logic in the target module. Reject stubs, comment-only changes, or scaffolding diffs. The solution must contain real, executable logic.

Include a section for test evidence. Describe tests that fail before the change and pass after. Provide the exact test output. Attach the unified diff showing the specific code changes. Ensure the diff applies cleanly with git apply. Verify that the host gate and CI pipeline are green before submitting.

Use the cios-model for analysis. If the primary model fails, follow the fallback chain: gemini, then groq, then openrouter, then local. If a backend times out, fail over immediately to the next remote in the chain. Do not extend a single call beyond the configured time cap.

Keep the document between 120 and 300 words. Start with a level two heading. Use plain ASCII punctuation. Avoid code fences. Use factual, concise sentences. Do not restate development practices; let them shape the content. Ensure the report is minimal and complete. Every token must earn its place. Do not include redundant calls or extra prose. The goal is a clear, actionable record of the gap and its resolution. This ensures traceability and compliance with CIOS standards. The report serves as evidence for the merge decision. It must be accurate and verifiable. Do not invent file names or secrets. Stick to the provided source tree facts. This template standardizes how engineering teams document and close feature gaps in the CIOS kernel and related applications.
