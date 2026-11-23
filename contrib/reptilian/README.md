# Reptilian

A programming language for concurrent software with a low learning curve
and a clear path to native performance.

Status: **v1.6.2**. The v1.0 "First Breath" milestone — the kernel entry
point is a Reptilian function that boots in QEMU — is **landed**:
`rept build --os` emits a freestanding object and `rept kernel` produces
a bootable ELF. Verified 2026-11-23: `examples/kernel_hello.rep` boots
in QEMU and prints `hello from reptilian` plus the usable-memory byte
count on COM1. See `docs/12-os-roadmap.md`.

## Build

    cargo build --release

## Usage

    rept run    <file.rep>             # tree-walking interpreter
    rept run    --jit <file.rep>       # JIT typed functions
    rept run    --connect <addr> <file.rep>
    rept build  <file.rep> -o out      # native executable
    rept build  --os <file.rep> -o out.o [-T linker.ld]   # freestanding object
    rept kernel <file.rep> -o kernel.elf [--linker linker.ld]   # bootable ELF (QEMU -kernel)
    rept check  [--strict] <file.rep>  # types + borrow + manual + arena + tensor
    rept lint   [--strict] [--deny-warnings] <file.rep>  # linter (see below)
    rept fmt    [-w] <file.rep>        # canonical formatter
    rept serve  <port>                 # supervisor
    rept repl

## What works

- Everything from v0.9: bare-metal primitives, arena memory, tensor
  primitives, plus the freestanding build
- The `rept-elf` crate: ELF loader, boot interface, `MemoryMap` types;
  the boot entry in the C runtime fills `MemoryMap` from the multiboot
  memory map before calling `kernel_main`

## v1.0 "First Breath" (landed 2026-11-23)

- `rept build --os` emits a freestanding object from a Reptilian
  `kernel_main`
- `rept kernel` produces a bootable ELF in one command (the 64-bit
  kernel is wrapped in a 32-bit multiboot image, because QEMU's
  `-kernel` loader only accepts 32-bit ELFs)
- Serial console as the default `print` in `--os` mode
- A Reptilian `kernel_main` booting in QEMU, with `MemoryMap`
  (`usable_bytes` / `total_bytes`) filled from the multiboot map

Limit: `mmap.entries` works in the interpreter only; the native
backend rejects it with a clear error (a `List` of `MemoryRegion` is
not yet representable in freestanding code).

## Linting

`rept lint` runs the AST linter (`crates/rept-lint`) plus the `rept
check` diagnostics, surfaced as error-severity findings. It exits 1
when any error is found; warnings alone pass unless
`--deny-warnings` is given.

Default rules: `unused-let`, `unused-param`, `unused-loop-var`
(names starting with `_`, the `self` parameter, and agent handler
params are exempt), `shadowed-binding`, `empty-fn`,
`empty-handler`, `unreachable-after-return`, `constant-condition`,
`unused-fn` (`main` and `kernel_main` are exempt). `--strict` adds
`untyped-fn` (missing return-type or parameter annotation). The AST
carries no source spans, so findings name the enclosing scope
instead of a line number.

## Docs

Start at `docs/00-vision.md`, then `docs/12-os-roadmap.md`.
## Blockchain roadmap (1.1 → 2.0)

Reptilian is beginning an additive blockchain/Web3 development track. Release
1.1 introduces the standalone `rept-crypto` primitive crate. The complete
release gates and security boundaries are documented in
`docs/blockchain/ROADMAP-1.1-to-2.0.md` and
`docs/blockchain/SECURITY-BOUNDARIES.md`.

This does not yet make Reptilian a blockchain or smart-contract platform.
Consensus, a deterministic contract VM, contract syntax, wallet/key custody,
node networking, and Web3 tooling are later milestones. Do not use this
pre-release work to secure real assets.


## Blockchain development (1.2)

The experimental `rept-chain` crate provides canonical transaction, block,
receipt, address, signature-verification, and Merkle-root primitives. See
`docs/blockchain/1.2-blockchain-primitives.md`. This is not yet a blockchain
node, consensus implementation, contract VM, or production wallet.


## Reptilian 1.3 — Deterministic VM

The experimental `rept-vm` crate provides versioned deterministic bytecode,
static control-flow/stack verification, metered execution, isolated key/value
state, event logs, and rollback on execution failure. See
`docs/blockchain/1.3-deterministic-vm.md`. It is not an audited production VM.


## Reptilian 1.4 — Smart contracts

The experimental `rept-contract` crate adds a small stack-oriented contract DSL,
a compiler to the existing RVM1 bytecode, ABI metadata, deterministic deployment
initialization, per-instance persistent state, event topics, and public/private
function dispatch. See `docs/blockchain/1.4-smart-contract-language.md`.
The DSL is intentionally limited and is not a production authorization system;
contract state is in-memory and is not durable across process restarts.

## Reptilian 1.5 Local Node
See `docs/blockchain/1.5-local-blockchain.md` and crate `rept-node` for the experimental single-node ledger and JSON-RPC interface.


## Reptilian 1.6.0 — Peer Networking Foundation
See `docs/blockchain/1.6.0-peer-networking.md` and crate `rept-p2p`. This release adds signed peer identity handshakes, bounded message framing, and an in-memory peer book. It does not yet provide encrypted transport, automatic discovery, synchronization, or consensus; use only as a protocol foundation.


## Reptilian 1.6.1

See `docs/blockchain/1.6.1-secure-transport-discovery.md` for the Noise-encrypted peer transport and bounded peer discovery foundation. This remains a testnet prototype; QUIC and automatic peer management are deferred.


## Reptilian 1.6.2

See `docs/blockchain/1.6.2-peer-manager.md` for bounded peer lifecycle management, retry/backoff, reputation and persistence.
