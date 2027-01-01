# Define Concrete Purposes For Remaining E

<!-- drafted by the CIOS dev queue (job #8361, model tier mid); merged on green CI, reported -->
## Define concrete purposes for remaining empty animal-language folders  

The CIOS repository contains several placeholder directories named after animal languages (e.g.,`/kernel/fox/`, `/kernel/otter/`). These folders are intentionally empty until a clear, documented purpose is assigned. Before any source files are added, the team must decide the functional scope each language will cover, based on research of existing kernel subsystems and the projected test-net use cases.  

1. **Scope determination** - Conduct a brief survey of the kernel's current modules, identify gaps where a domain-specific language could simplify expression (for example, a declarative policy language for `sec_deny.c` or a high-level data-flow language for `vfs.c`). Record the rationale, expected benefits, and any required runtime support.  

2. **Ownership and review** - Assign a primary maintainer for each animal folder. The maintainer drafts a one-page proposal outlining the language's syntax, target subsystem, and integration points. Proposals are submitted as pull-request drafts and must receive at least two approvals before merging.  

3. **Test-net validation** - Once a purpose is approved, create a minimal test-net-only example that compiles with the freestanding C11 toolchain and exercises the intended kernel path. The test must fail when the folder remains empty and pass after the example is added.  

4. **Documentation update** - Add a concise entry to this markdown file summarizing the approved purpose, the responsible maintainer, and a link to the proposal. This ensures the queue remains transparent and prevents accidental implementation without consensus.  

Following this process guarantees that every animal-language folder serves a concrete, reviewed role, aligning with CIOS's paper-only development policy and keeping CI green.
