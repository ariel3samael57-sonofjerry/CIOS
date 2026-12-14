# Engres Write Gap Report Template For Mis

<!-- drafted by the CIOS dev queue (job #5073, model tier large); merged on green CI, reported -->
## ENGRES: Write gap report template for missing HDL primitives

This template standardizes gap reports for missing hardware description language primitives in the CIOS engineering feedback loop. Each report must identify the absent primitive, its intended subsystem, and the verification impact. Begin with a unique identifier following the pattern GAP-HDL-YYYYMMDD-NNN. State the primitive name, category (combinational, sequential, interface, or analog), and the target architecture (x86_64, aarch64, riscv64). Describe the functional specification in one paragraph using only ASCII characters. List the dependent modules from the kernel source tree that require this primitive for compilation or simulation. Record the current workaround if any, noting whether it uses software emulation, a substitute primitive, or a deferred implementation. Specify the test vector requirements: input stimulus, expected output, and timing constraints. Define the acceptance criteria as a pass condition for the regression suite. Include the assigned engineer, target milestone (M6 through BORG), and a risk rating (low, medium, high) based on schedule impact. Attach the simulation log excerpt that demonstrates the gap. The report must not exceed 300 words and must not contain code fences or markdown formatting beyond the required heading. Store the completed template in the engineering queue under docs/queue/ with the identifier as the filename.

<!-- drafted by the CIOS dev queue (job #10943, model tier large); merged on green CI, reported -->
## ENGRES: Write gap report template for missing linalg ops

ENGRES identifies gaps in linear algebra support for kernel fitness and regime modules. The template records each missing operation, its required signature, and the exact source files that would call it. Reports list only operations absent from current freestanding C11 sources in kernel/. Each entry states the calling context, the expected numeric behavior, and the test vector that would fail without the implementation. 

Paper-only constraints apply throughout. No mainnet addresses, keys, or live orders appear. Fallback model chain runs as gemini then groq then openrouter then local. Acceptance requires real logic inserted into the target file, not comments or stubs. Tests must fail before the change and pass after. Host gate plus CI must both report green. Evidence consists of captured test output and the exact unified diff that produced the result.

The template format uses plain headings followed by short factual paragraphs. It records file paths, line counts, and measured outcomes only. No scaffolding or placeholder functions are accepted. Reports remain between 120 and 300 words and contain only ASCII punctuation.
