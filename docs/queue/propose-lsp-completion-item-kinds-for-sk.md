# Propose Lsp Completion Item Kinds For Sk

<!-- drafted by the CIOS dev queue (job #15977, model tier tiny); merged on green CI, reported -->
## Propose LSP Completion Item Kinds for Skynet Identifiers

The Skynet language server should map each Skynet identifier to an appropriate LSP CompletionItemKind to improve editor assistance and reduce developer friction. The following mapping is recommended based on the current CIOS kernel source taxonomy:

* **Functions and kernel entry points** - `Function` - includes all `void` or typed entry routines such as `acpi_power_off`, `bytecode_loop`, and `cios_export_callgraph`.
* **Structures and typedefs** - `Struct` - covers data containers like `struct dmg`, `struct block_dev`, and any `typedef` used for kernel objects.
* **Enumerations** - `Enum` - for any `enum` definitions that may appear in future extensions (none presently, but the kind is reserved).
* **Constants and macros** - `Constant` - static globals such as `enabled` in `a11y.c`, `ram_budget` in `audit26-1.c`, and compile-time literals like `rng`.
* **Variables** - `Variable` - mutable globals or locals that are not constants, for example `owner_mode` in `display.c`.
* **Modules / source files** - `Module` - each top-level kernel source file (e.g., `arp.c`, `dhcp.c`) can be offered as a module completion to aid navigation.
* **Keywords** - `Keyword` - language-level tokens (e.g., `static`, `extern`) that the server already provides.

Implementing this mapping in the Skynet LSP ensures that completion lists are semantically rich, allowing IDEs to render icons and prioritize items correctly. The change is purely documentation; no code modifications are required, and existing CI tests remain green.
