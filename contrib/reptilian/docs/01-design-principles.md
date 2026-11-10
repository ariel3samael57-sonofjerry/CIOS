# Design Principles

1. **Dynamic first, static when you want it.** No feature may require
   types to run. Types are annotations that improve performance and
   catch errors; they are never mandatory.

2. **No shared mutable state between agents.** Enforced by the runtime
   and by the type system. The only exception is an explicitly shared
   `Arc` handle produced by `shared(...)`.

3. **Small surface area.** Every new keyword must remove two existing
   ones or be rejected.

4. **One binary.** The compiler, REPL, formatter, checker, and LSP are
   the same executable with different subcommands.

5. **Two backends, one semantics.** The tree-walking interpreter and
   the native backend must agree on observable behavior. Any divergence
   is a bug in one of them.