# CIOS language roadmap

- Host: EC2 t3.micro (`ip-172-31-35-184`, Amazon Linux 2023)
- Written: 2026-11-16, about 12:15 PM America/New_York
- Sources: `~/cios/languages` (Drive snapshots), `~/cios/repo` (`contrib/` and `lang/skynet`), a read-only Drive listing, `~/cios/out/test_report_2026-11-16.md`, the earlier language conversations under `/workspace/knowledge/convos/`, and public design notes on comparable languages (Zig/Rust systems languages, Move/Solidity/Cairo contract languages).
- Rules followed: work was `nice -n 10`; Drive was read-only; `~/cios/bin/lang-sync.sh` and `ec2/lang-sync-*` were not touched; the paper krakenbot process was not touched; nothing was pushed or opened as a PR.

Repo clone is on local branch `ec2/language-roadmap` at commit `3db6acb` (the static-test fix only). Drive-only edits live under `~/cios/languages`. The sync job should pick those up later.

---

## Questions for Ariel

These are the decisions that actually block useful work. Suggested answers are in parentheses, not taken.

1. **SEAL vs Skynet.** Both are systems languages aimed at operating systems, hardware, and reliable native code. Skynet is already named as CIOS's kernel language (v0.1 interpreter, then bytecode, then freestanding C). SEAL 3.5 is a much more complete hosted language (packages, TCP, HTTP, LSP, C backend). Should Skynet stay the kernel/freestanding language and SEAL stay the hosted/userland language, or do you want them merged?
2. **AI lang 1.1.0 closed-loop.** v1.1 removes the human gate, turns off release signatures, disables the safety governor, and runs the OS-upgrade cycle unconditionally. v1.0 keeps those gates. I did not run the ecosystem or OS-upgrade loops. Should 1.0 stay the official line, and should 1.1 be parked until you say otherwise?
3. **Reptilian in the repo.** The repo still has v1.0 "First Breath". Drive is at 1.6.2 (crypto, chain, VM, contracts, local node, peer networking, peer manager). Import 1.6.2 into `contrib/reptilian` once we are on a machine that can run `cargo test`, or keep 1.0 in the repo for now?
4. **Empty animal-language names.** There are thirteen empty Drive folders (plus the typo **Pengiun**). I proposed two or three CIOS-shaped niches for each below, chosen so they do not copy Skynet, SEAL, Reptilian, AI lang, or Recon. Which ones should we actually start, and which should stay placeholders?
5. **Pengiun.** Rename the folder to **Penguin** (Linux-edition userspace language is the obvious niche), or keep the current spelling on purpose?
6. **Satan and Skull.** I will not invent a purpose that leans on the shock value of the names. Historical SATAN was a 1990s "Security Administrator Tool for Analyzing Networks" (an auditor, not an attack tool). Are Satan and Skull real names you want kept, acronyms, or temporary labels to change?
7. **Recon and Repcon.** The repo already notes that Recon may later merge into SEAL or be archived. Is **Repcon** that merge, a Recon+Reptilian audit/ledger language, or a separate thing? Recon now has a lab-only runner (no network).
8. **Python folder.** On Drive this is STEM modules and two programs (`ebike_designer`, `nootropic-md-lab`), not a language implementation. Leave it as a STEM library collection, or do you still want a CIOS Python-like language (that would overlap the empty **Snake** proposal)?

---

## What was started on the server (this pass)

| Change | Where | Result |
| --- | --- | --- |
| Fix stale `tests/static-test.sh` banner check (`AIOS Bootstrap Kernel` → current `console_write("CIOS ")`) | `~/cios/repo` branch `ec2/language-roadmap`, commit `3db6acb` | **PASS** — `./tests/static-test.sh` prints `Static CIOS kernel tests passed.` |
| Fix AI lang TypeScript build: add missing `src/errors.ts` (`AIError`), `tsconfig.json`, and `devDependencies` (`typescript`, `@types/node`) | `~/cios/languages/AI/official-release` (1.0.0) and `release-1.1.0` | **PASS** — `tsc --noEmit` succeeds for both 1.0.0 and 1.1.0. The compiler from v0.7 / repo v0.1.1 is still not merged; `npm test` remains a placeholder. The 1.1 closed-loop was not executed. |
| Add a minimal RECON 0.6 interpreter, checker, formatter, and test runner | `~/cios/languages/Recon/recon-0.6/recon.py` | **PASS** — 10/10 tests from `tests.txt`. Lab fixture only (`*.northwater.lab`). No sockets, no scanning, no live infer API. |

Disk after this work: about 6.2 GB of 30 GB. `node_modules` used for the TypeScript check were removed afterward so a later Drive sync would not upload them; run `npm install` in either AI lang tree to rebuild. The paper krakenbot was left running.

---

## Languages with code

Ideas marked **start now** are small and safe. The rest wait on your answers or on a bigger machine.

### Skynet (v0.1)

**Smart contracts / Web3 (queued 2026-11-16).** See the dedicated section below. Phase-1 pure libraries and Solidity templates are `tiny-ok`; local-chain tests, Sepolia deploy tooling, indexers and Web5 need a mid model; DSL-to-Solidity via `ai.gen` and later Vyper/Move emitters need a bigger model. No mainnet, no real wallets.

**State.** Working systems language for CIOS. Tree-walking Python 3 interpreter, `SPEC.md`, examples (hello, fizzbuzz, closures, Result), pytest suite. Present in the repo (`lang/skynet`), the Drive folder `Skynet/Skynet v0.1/`, and `~/cios/languages/Skynet`. Tests: **49 passed** in the repo tree, **54 passed** in `~/cios/skynet`, **49 passed** on the Drive snapshot (2026-11-16 test report). No venv is kept in the languages snapshot.

**Niche.** The language that should lower to freestanding C for the CIOS kernel: no null, immutable by default, `Ok`/`Err` as data, small surface. Comparable direction: Zig's explicit freestanding/allocator style and Rust's `Result`, but much smaller than either, and pointed at CIOS rather than Linux.

**Next ideas** (value × effort, high first):

1. **Start now.** Keep the v0.1 suite green on the server (`python3 -m pytest` in `lang/skynet`) and treat `SPEC.md` as the contract for later stages. Low effort, already passing.
2. **Start now.** Add one kernel-shaped example (a tiny journal or Result-returning syscall stub in Skynet source) without a C backend yet. Low effort, makes the kernel target concrete.
3. Design the bytecode VM instruction set and a single compile-to-bytecode path still interpreted in Python. Medium effort, this is already item 1 in the Skynet README roadmap.
4. Pin operational semantics (overflow, division, string indexing) with more targeted tests before any C codegen. Medium effort.
5. Sketch the C-codegen ABI against `docs/contracts/userland-abi.md` — do not invent a second syscall table. Medium effort.
6. Self-hosting plan (rewrite the compiler in Skynet) after the C backend exists. High effort, later.
7. Freestanding bootstrap on the GPU/QEMU instance, not on this 1 GB box. High effort, blocked on hardware.

### SEAL (3.5.0)

**State.** Python compiler `sealc.py` 3.5.0 with interpreter and C backend, stdlib (fs, io, net, os, mem), VS Code/LSP skeleton, examples, docs, 9 tests. Drive current zip is `SEAL-3.5.0`; repo `contrib/seal/` matches this release. Tests: **9 passed** (Drive and contrib) on 2026-11-16. `python3.11 sealc.py version` and `sealc.py test` work on this server. Native compile was not run here (would need a C toolchain and more RAM than we should spend). A long zip history (0.10 through 3.5) remains on Drive.

**Niche.** Hosted, general-purpose systems language: packages, TCP, HTTP GET, process/env, diagnostics, a path to native code. Original brief was "for use by navy seals" covering hardware, OS, comms, mesh/Tor-like networking, and blockchain. That last part now overlaps Skynet (OS/kernel), Reptilian (blockchain/P2P), and any future mesh language. Until you answer question 1, the practical split is: SEAL for userland programs on CIOS/Linux, Skynet for the kernel.

**Next ideas:**

1. **Start now.** Keep `sealc.py test` in the server test sweep (already passing).
2. **Start now.** Write a one-page "SEAL vs Skynet vs Reptilian" contract in the repo docs, after you answer question 1, so new work does not rebuild syscalls, consensus, or a second kernel.
3. Add a small CIOS journal/telemetry example in SEAL that uses the existing `cios_journal.py` hook, not a new log format. Low effort.
4. Expand diagnostics and stdlib tests (JSON/hash/os primitives added in 3.1–3.5). Medium effort.
5. Bring the C backend under a light, hosted-only test on a bigger instance; do not add a SEAL-specific syscall table (`CONTRACTS.md` already forbids this). Medium/high effort.
6. Mesh/Tor-like libraries (`SEAL Mesh` in the original design) only if you do not assign that niche to Dolphin or another empty language. High effort, needs your call.
7. Package/signing work should call CIOS `mkupdate` / Ed25519, not invent a second update format.

### Reptilian (Drive 1.6.2, repo 1.0.0)

**Smart contracts / Web3 (queued 2026-11-16).** See the dedicated section below. Phase-1 pure libraries and Solidity templates are `tiny-ok`; local-chain tests, Sepolia deploy tooling, indexers and Web5 need a mid model; DSL-to-Solidity via `ai.gen` and later Vyper/Move emitters need a bigger model. No mainnet, no real wallets.

**State.** Rust workspace. Drive 1.6.2 "peer manager" is the current tree in `~/cios/languages/Reptilian/reptilian` (189 files, 21 test files, crates including `rept-crypto`, `rept-chain`, `rept-vm`, `rept-contract`, `rept-node`, `rept-p2p`, plus the original lexer/parser/runtime/CLI/LSP/native/ELF crates). Repo `contrib/reptilian` is still **v1.0.0 "First Breath"** and lacks the blockchain crates. `cargo test` was **skipped** on this box: no Rust toolchain, and a compile would exceed 913 MiB RAM. The Python CIOS journal hook **passed** (5 tests). Docs describe 1.1–1.6.2 as experimental and not for real assets.

**Niche.** Concurrent language with a low learning curve and a native path, plus an additive blockchain track: deterministic metered VM, a small contract DSL, local node, signed peer identity, Noise transport, bounded peer manager. Comparable ideas: Move's linear assets (do not copy or drop value types), deterministic metered execution like other contract VMs, and durable state — 1.4 still keeps contract state in memory only.

**Next ideas:**

1. **Start now.** Document the 1.0 (repo) vs 1.6.2 (Drive) gap in the roadmap and do not mix the trees by hand on this box.
2. **Start now.** After you answer question 3, plan a snapshot import of 1.6.2 into `contrib/reptilian` on a larger instance, then run `cargo test`. Do not install Rust here.
3. Durable contract state across restarts (the 1.4 limitation). High value, medium effort, needs tests and an explicit "not for real assets" flag.
4. Move-like linear resource types for contract values so tokens cannot be silently copied or dropped. High value, high effort.
5. Peer-manager tests that stay in-memory and do not open real network ports. Medium effort, once cargo is available.
6. Stop any roadmap work that reimplements paging, a VFS, or interrupts — CIOS already has those (`CONTRACTS.md`).
7. Consensus and mainnet-like networking wait for a later milestone; keep this on a testnet prototype footing.

### AI lang (repo v0.1.1 working compiler; Drive 1.0.0 official + 1.1.0 closed-loop)

**Smart contracts / Web3 (queued 2026-11-16).** See the dedicated section below. Phase-1 pure libraries and Solidity templates are `tiny-ok`; local-chain tests, Sepolia deploy tooling, indexers and Web5 need a mid model; DSL-to-Solidity via `ai.gen` and later Vyper/Move emitters need a bigger model. No mainnet, no real wallets.

**State.** Two layers:

- **Repo `contrib/ai-lang` v0.1.1:** parser, TypeScript transpiler, grammar, tests, benchmark. **38 tests passed** on 2026-11-16 (`npm install`, `tsc`, `npm test`).
- **Drive 1.0.0 official release** (28 files in the languages snapshot): consolidated Phase 0–5 TypeScript modules (`selfdebug`, `feature_store`, `release_runner`, `os_upgrade`, `ecosystem`, `enriched-manifest`) plus `.ai` std modules. The v0.7 compiler (lexer/parser/typechecker) was **not** merged. `npm test` is a placeholder. `tsc --noEmit` previously failed (missing `@types/node` and `./errors`). **Now typechecks** after this pass.
- **Drive 1.1.0:** same tree, but the ecosystem cycle is closed-loop (no human gate, no signatures, OS upgrade always runs). Also typechecks now. I did not run it.

Historical zips v0.1–v0.9.1 and phase folders remain on Drive and were not unpacked here.

**Niche.** CIOS's AI-facing language: typed inference, self-debug, feature absorption from other languages, and (carefully gated) self-release. It should not become a second kernel or a second update format. The `os_upgrade` module should only talk to existing CIOS signed updates.

**Next ideas:**

1. **Start now (done in this pass).** Restore a clean TypeScript build for 1.0 and 1.1.
2. **Start now.** Merge the v0.1.1 / v0.7 compiler into the 1.0 tree so `aic` actually parses `.ai` files, then port a few of the old tests. Medium effort, highest value, still safe if 1.1 stays unused.
3. Add a real test script for 1.0's TypeScript modules (selfdebug, feature ranking) with temp dirs, no OS mutation. Medium effort.
4. Keep human_gate and require_signature on in any runner we execute on the server. Policy, not a large patch.
5. Replace the placeholder `inferRuntime` declaration with a gated stub (same idea as Recon's infer budget). Medium effort.
6. Do not let 1.1 write to the kernel, Drive, or GitHub from an ungated loop.
7. Generate CIOS update packages only through `tools/mkupdate`. Medium effort, later.

### Recon (0.6)

**State.** Playbook language: mission/flag/note, hosts/ports/http/cert/people/search, and a budgeted `infer`. Grammar + 8 example playbooks + `tests.txt` were on Drive; there was no interpreter. Repo `contrib/` explicitly left Recon out. This pass added `recon.py` (run/check/fmt/test). **10/10 tests pass.** Builtins use a fixed six-host `*.northwater.lab` fixture. No network. `infer` is a deterministic stub (2 calls per run). Drive also has `SEAL-0.62.0.zip` and `ai-grammar.ebnf` inside the Recon folder, plus skipped `imagine_images`.

**Niche.** A defensive operator-playbook language for CIOS security work: survey a known scope, flag odd services and expired certs, write a short brief. The example `brief.recon` already says "Do not give exploit steps." It is closer to a constrained osquery/playbook DSL than to a general language. It should not grow into a scanner of arbitrary internet hosts.

**Next ideas:**

1. **Start now (done).** Minimal runner + the 10 tests.
2. **Start now.** Hook `python3 recon.py test` into `~/cios/bin/test-all.sh` when you next edit that script (not done here, to avoid colliding with other work).
3. Add a machine-readable fixture file so the lab data is not hardcoded. Low effort.
4. Decide with you whether Recon stays standalone, merges into SEAL, or becomes Repcon (question 7).
5. A real `infer` backend, still hard-capped at 2 calls, only when you provide an API key or the GPU instance. Medium effort.
6. Read-only reports over CIOS telemetry (journal lines), never raw packet capture, on a clearly named lab interface. Medium effort, later.
7. Do not add live network scan builtins.

### Python folder (not a language)

**State.** Drive `Programming Languages/Python` holds STEM module collections (Earth Science, Genomics, HEP, Materials, Quantum Chemistry, etc.) and two programs (`ebike_designer`, `nootropic-md-lab`), plus collab_builder zips. The languages snapshot has only a placeholder README (335 bytes). Nothing was copied from Drive, to save space.

**Niche.** A library/program collection for the STEM edition, not a new language. A Python-like CIOS scripting language would belong under **Snake** (or a stated rename), not this folder.

**Next ideas:**

1. **Start now.** Leave the folder as STEM content; do not invent a language here.
2. **Start now.** When Drive sync is writing, keep STEM zips on Drive and only inventory them — do not unpack them onto this 30 GB disk.
3. Later, on a larger disk, catalog which modules are real code vs. archives.
4. If you want those programs maintained, do it as programs, with tests, not as a language project.
5. If you want a CIOS scripting language, use Snake (question 8).

---

## Empty folders

Each Drive folder is empty except a 55-byte placeholder written on 2026-11-16. Older empties (Dolphin, Shark, Whale) date from 2026-10-22; the rest were created 2026-11-16. Candidate purposes are proposals only. They are framed so they do not overlap Skynet (kernel), SEAL (hosted general systems), Reptilian (chain/P2P/contracts), AI lang (AI engine), or Recon (defensive playbooks).

### Dolphin (created 2026-10-22)

1. **Mesh / Tor-like overlay language** — describe routes, hops, and peer policies for CIOS's planned multi-hop network, as data, not a new crypto stack. Distinct from Reptilian's chain P2P and from SEAL's general TCP.
2. Secure session / protocol language for authenticated, intermittent links (the "pod" stays in contact when the link drops).
3. Embedded sensor/telemetry query language for bandwidth-poor nodes.

### Eagle (2026-11-16)

1. **Observability / policy language** — declare what a node may log and what a dashboard may show, compiled onto the existing journal/telemetry contracts.
2. High-level "overview" language for the Activist edition (campaigns, publishes, audits) without kernel access.
3. Declaration language for edition images (what an Eagle "view" of a CIOS node includes).

### Hawk (2026-11-16)

1. **Watch / alert language** — rules that sit on telemetry and signed updates ("tell me when this service restarts or a hash changes"). Distinct from Eagle (Hawk acts, Eagle describes).
2. Military-edition status/reporting DSL, read-only, no command-and-control of weapons or exploits.
3. Health-check language for the Cloud OS / EC2 nodes.

### Octopus (2026-11-16)

1. **Module/plugin composition language** — user-chosen CIOS modules, capabilities, and wiring. Fits "user-chosen modules" from the plan, and is not a general programming language.
2. Concurrent orchestration language (many arms, explicit joins) for userland services, not the kernel scheduler.
3. Connector language for outside services (Drive, GitHub, exchanges) with allow-lists.

### Pengiun (2026-11-16; spelling likely typo)

1. **Linux-edition userspace language** (KDE/GNOME packaging, services, desktop policy). Name would match the penguin if you rename it.
2. Package build/recipe language for CIOS-on-Linux, not a kernel language.
3. Distro installer/config language for the Linux editions only.

### Repcon (2026-11-16)

1. **Merge of Recon into a signed, replayable audit language** (findings become a ledger Recon cannot currently write).
2. Recon + Reptilian: defensive findings anchored on the local chain, still lab-scoped.
3. A reserved name for "Recon 1.0" after the 0.6 runner exists — in which case we should not also invent a new language.

### Satan (2026-11-16)

Purpose depends on question 6. If you want to keep a security-auditor meaning (the 1990s SATAN tool was an administrator auditor), a possible niche is a **read-only configuration auditor** for CIOS nodes (permissions, open ports on the lab fixture, signed-update freshness). I will not start this folder until you confirm the name and the scope. It must not become an attack or exploit language.

### Satan - purpose confirmed (2026-11-29)

Adam assigned SATAN the security-tooling role on 2026-11-29 (firewall and
security assessment tools, a network patcher, and OS exploit search + patch
tools). That assignment confirms the name and the scope the 2026-11-16
entry was waiting for. SATAN is the security auditor: defensive only, it
must not become an attack or exploit language. Design:
languages/Satan/DESIGN.md; tools: /root/cios/satan/ (v0.1.0).

### Sea Horse (2026-11-16)

1. **Persistence / hold-state language** — durable, explicit, conservative data layouts for safety-critical settings (a "hold position" language). Distinct from Reptilian contract state.
2. Wallet-and-key *policy* language (when a key may be used, never the key material itself). Wallet backups stay off limits.
3. Companion "small marine" language for SEAL standard-library experiments, only if you want that pairing.

### Shark (created 2026-10-22)

1. **Safe packet/filter language** in the spirit of a tightly sandboxed BPF: allow/deny on CIOS sockets, no payload exploits.
2. Kali-like *edition* defense tooling language (hardening checks, not offensive payloads).
3. High-performance network policy language for the Cloud OS edge. Overlap with Recon is avoided by making Shark about filters/policy, Recon about operator playbooks.

### Skull (2026-11-16)

Purpose depends on question 6. Possible sober niches, if you keep the name: **identity/revocation language** (who a node trusts), or a **secure-deletion / retention policy** language for logs. I will not start it until you confirm the name.

### Snail (2026-11-16)

1. **Slow-and-correct verification language** — proofs, invariants, model-checking stubs for Skynet/SEAL programs.
2. Incremental/batch language for jobs that must be pause-safe on small hardware (this t3.micro included).
3. Formal spec language that generates tests, not runtime code.

### Snake (2026-11-16)

1. **CIOS userland scripting language** with a familiar Python-like surface, running on Skynet or SEAL primitives. Distinct from the Drive Python STEM folder.
2. STEM-edition teaching language (tight sandbox, no raw syscalls).
3. Glue language for finance-arm *paper* research scripts, never live orders unless you say so.

### Whale (created 2026-10-22)

1. **Cloud OS / large-storage orchestration language** — volumes, snapshots, instance roles, budget caps. Fits the billable Cloud OS idea.
2. Bulk data/transform language for large ledgers and journals (append-only, explicit memory caps).
3. Fleet language: many CIOS nodes, one description, no per-node shell scripts.

---



## Web3, Web4, Web5 and smart contracts (approved 2026-11-16, expanded the same day)

Ariel asked the **AI language**, **Skynet** and **Reptilian** themselves to grow
blockchain and smart-contract capability, with about six months of small queued
jobs on this t3.micro. The queue is all **S** pieces (about 1–3 hours of server
time each), chained with dependencies, one job per 2-hour cycle. Each job is
tagged `tiny-ok`, `mid`, or `needs-bigger-model`. Mid and large jobs stay
`blocked-needs-bigger-model` until a bigger backend is configured. Faucet
funding is `ask-Ariel`.

**Hard rules (every job):** never touch real wallets, wallet backups or private
keys; no mainnet sends; nothing financial is automated without Ariel; testnets
only (Sepolia, Bitcoin testnet); ephemeral test keys are chmod 600 and never
committed; faucet funding is manual.

**Web4** is undefined. The weekly language-research job tracks it; nothing
is implemented under that name until Ariel picks a meaning.

**Reptilian 1.2** has **not** been imported into `contrib/reptilian` (repo is
still v1.0.0 "First Breath"). The newest tree on the server is Drive **1.6.2**.
Do not import 1.2 or 1.6.2 without asking Ariel.

### Tracks (about 26 weeks)

| Weeks | Track | What happens |
| ---: | --- | --- |
| 1–2 | Toolchain + Phase-1 libraries | Hashing, encodings, addresses, ABI subset, mocked JSON-RPC and Bitcoin reads; inventory solc and a RAM-safe local EVM; pattern lints. Mostly `tiny-ok`. |
| 3–6 | Self-hosting codegen | Each language gets a DSL-to-Solidity emitter and templates (ERC-20/721/1155, multisig, escrow, vesting, DAO voting, NFT drops). The languages write generator code through the Skynet `ai.gen` loop (`needs-bigger-model`). |
| 7–10 | Testing | Compile every generated contract; unit-test on a local chain (anvil or a lighter in-process EVM if RAM is tight); fuzz if Foundry fits; run pattern lints; consider Slither only if disk/RAM allow. |
| 11–14 | Testnet deploy (Sepolia only) | Public RPC, ephemeral test keys, manual faucet (ask Ariel). Mainnet is never used without his explicit approval. |
| 15–18 | Reading and indexing | Event/log decoder, a block indexer for contracts we generated, Bitcoin read tools. |
| 19–22 | Web5 + later emitters | DIDs (`did:key`, `did:web`), Verifiable Credentials verification; Vyper/Move emitters (`needs-bigger-model`). Web4 stays research-only. |
| 23–26 | Docs and sync | Examples and a tutorial per language, then GitHub/Drive additive sync through the existing jobs. |

### Per-language note

- **AI lang:** stdlib modules under the official 1.0 / repo `contrib/ai-lang` line (not the ungated 1.1 closed-loop).
- **Skynet:** a `web3` stdlib next to the existing `ai` and `fs` stdlibs on the server's v0.1.1 tree.
- **Reptilian:** extend the Drive 1.6.2 tree (`rept-crypto` / chain crates already exist there). Do not mix that tree into repo 1.0 by hand on this box.

Jobs live in the CIOS queue (milestone `SC`, kind `smart-contract`). The nightly
summary has a **Smart contracts** progress line (done, left, weeks remaining).

## Suggested order after your answers

1. You answer the eight questions above (especially SEAL vs Skynet, AI lang 1.1, and which empty names are real).
2. Sync job (already being built separately) opens a PR for `ec2/language-roadmap` and, after checks are green, mirrors the AI lang and Recon workspace changes into dated Drive folders without changing existing Drive files.
3. Merge the AI lang compiler (v0.1.1 / v0.7) into the 1.0 tree, still with human gates on.
4. Hook `recon.py test` into the server test sweep.
5. On a larger or GPU instance: Reptilian 1.6.2 `cargo test`, Skynet bytecode work, SEAL native tests. Not on this t3.micro.
6. Work the Smart-contract / Web3 S-job chain (milestone SC) at one job per cycle. Mid/large jobs wait for a bigger model. Web4 stays research-only until you define it.

## Auto-expanded

Changelog:
- 2026-12-01 (2026-W49): accepted 10 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-01 (2026-W49): accepted 15 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-01 (2026-W49): accepted 10 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-11-30 (2026-W49): accepted 12 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-11-30 (2026-W49): accepted 11 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-11-30 (2026-W49): accepted 13 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-11-30 (2026-W49): accepted 1 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-11-29 (2026-W48): accepted 16 item(s). From /root/cios/out/roadmap_proposals/2026-W48.md.
- 2026-11-29 (2026-W48): accepted 16 item(s). From /root/cios/out/roadmap_proposals/2026-W48.md.
- 2026-11-29 (2026-W48): accepted 15 item(s). From /root/cios/out/roadmap_proposals/2026-W48.md.
- 2026-11-29 (2026-W48): accepted 15 item(s). From /root/cios/out/roadmap_proposals/2026-W48.md.
- 2026-11-29 (2026-W48): accepted 15 item(s). From /root/cios/out/roadmap_proposals/2026-W48.md.
- 2026-11-29 (2026-W48): accepted 16 item(s). From /root/cios/out/roadmap_proposals/2026-W48.md.
- 2026-11-28 (2026-W48): accepted 7 item(s). From /root/cios/out/roadmap_proposals/2026-W48.md.
- 2026-11-28 (2026-W48): accepted 6 item(s). From /root/cios/out/roadmap_proposals/2026-W48.md.
- 2026-11-28 (2026-W48): accepted 11 item(s). From /root/cios/out/roadmap_proposals/2026-W48.md.
- 2026-11-28 (2026-W48): accepted 8 item(s). From /root/cios/out/roadmap_proposals/2026-W48.md.
- 2026-11-28 (2026-W48): accepted 16 item(s). From /root/cios/out/roadmap_proposals/2026-W48.md.
- 2026-11-28 (2026-W48): accepted 11 item(s). From /root/cios/out/roadmap_proposals/2026-W48.md.
- 2026-11-28 (2026-W48): accepted 16 item(s). From /root/cios/out/roadmap_proposals/2026-W48.md.
- 2026-11-28 (2026-W48): accepted 11 item(s). From /root/cios/out/roadmap_proposals/2026-W48.md.
- 2026-11-28 (2026-W48): accepted 18 item(s). From /root/cios/out/roadmap_proposals/2026-W48.md.
- 2026-11-24 (2026-W48): accepted 17 item(s). From /home/ec2-user/cios/out/roadmap_proposals/2026-W48.md.
- 2026-11-16 (2026-W47): accepted 10 item(s). From /home/ec2-user/cios/out/roadmap_proposals/2026-W47.md.

### 2026-W47
- **Add rolling Sharpe and Sortino ratio calculations to paper-evolve fitness evaluation** (Now, KRAKEN, code): Extends paper strategy evaluation with downside-risk metrics on historical OHLC data without live network or orders.
- **Implement ATR-based trailing stop simulator for paper krakenbot engine** (Now, KRAKEN, code): Adds paper-only volatility-adjusted exit simulation logic to the backtest framework.
- **Add walk-forward rolling window cross-validation runner for paper candidate strategies** (Now, KRAKEN, test): Implements out-of-sample parameter robustness checks strictly on local offline history fixtures.
- **Implement regime detection filter using dual EMA slope and ADX in paper evolve** (Now, KRAKEN, code): Introduces trend-vs-ranging market classification logic to evaluate strategy performance by regime in paper mode.
- **Write test suite for paper position sizing under simulated percentage risk limits** (Now, KRAKEN, test): Validates invariant bounds on simulated portfolio drawdowns within the paper execution simulator.
- **Add kernel-shaped journal syscall stub example to Skynet language source tree** (Now, LANG, code): Provides a standalone Result-returning logging example in Skynet without requiring C compilation or syscall changes.
- **Integrate Recon test runner into server static test sweep script** (Now, LANG, test): Hooks existing offline lab runner `recon.py test` into `tests/static-test.sh` to keep CI passes green.
- **Document interface contract between SEAL stdlib logging and CIOS journal hook** (Now, LANG, doc): Defines a pure documentation spec aligning `cios_journal.py` usage across userland without creating new log schemas.
- **Extract boot memory map parser into a host-testable unit** (Now, M0, code): Decouples physical address range parsing from freestanding kernel code so it runs under host unit tests.
- **Draft minimal ERC-20 reference template for testnet verification tests** (Now, SC, smart-contract): Adds an isolated, memory-efficient Solidity ERC-20 contract strictly for local EVM unit tests without live deployments.

### 2026-W48
- **Krakenbot: Implement walk-forward backtest harness for paper strategy** (Now, KRAKEN, code): Build a paper-only backtest loop that validates strategy logic without live execution.
- **Krakenbot: Add risk management module for paper trading** (Now, KRAKEN, code): Implement position sizing and stop-loss logic for paper trading simulations.
- **Krakenbot: Generate historical data study report** (Now, KRAKEN, doc): Analyze past paper trading outcomes to identify fitness improvements.
- **Krakenbot: Implement indicator library for paper strategy** (Now, KRAKEN, code): Add technical indicators (RSI, MACD) for paper trading signal generation.
- **Krakenbot: Optimize fitness function for paper evolve** (Now, KRAKEN, code): Refine the fitness metric to better evaluate paper trading performance.
- **Skynet: Implement bytecode interpreter for kernel** (Next, M0, code): Build a basic bytecode interpreter for Skynet to support kernel execution.
- **SEAL: Add package manager for hosted language** (Next, LANG, code): Implement a simple package manager for SEAL to handle dependencies.
- **AI lang: Extend Solidity generator with vesting template** (Next, SC, code): Add vesting contract template to AI lang's Solidity generator.
- **Recon: Add network scanner for lab environment** (Later, LANG, code): Implement a basic network scanner for Recon in a lab-only context.
- **Skynet: Add memory management module** (Later, M1, code): Implement basic memory allocation and deallocation for Skynet kernel.
- **SEAL: Add TCP socket support** (Later, LANG, code): Extend SEAL with TCP socket functionality for network communication.
- **AI lang: Add linter for TypeScript code** (Later, LANG, toolchain): Implement a linter for AI lang's TypeScript components.
- **Skynet: Add scheduler for SMP support** (Later, M2, code): Implement a basic scheduler for Skynet to support symmetric multiprocessing.
- **SEAL: Add HTTP client** (Later, LANG, code): Implement an HTTP client for SEAL to handle web requests.
- **AI lang: Add test harness for Solidity contracts** (Later, SC, test): Build a test harness for AI lang's generated Solidity contracts.
- **Enable AI lang 1.1.0 closed-loop** (Next, LANG, doc): Removes human gates and safety governor, requiring explicit approval. (former ask-Ariel item; decide from research and report)
- **Define Web4** (Next, LANG, doc): Requires a human decision to define the scope and purpose of Web4. (former ask-Ariel item; decide from research and report)

### 2026-W48
- **Add Bollinger Bands indicator to Kraken‑bot paper pipeline** (Now, KRAKEN, code): Pure Python implementation, no live data, runs on stored price CSVs.
- **Implement walk‑forward backtest loop for existing strategies** (Now, KRAKEN, code): Uses saved market snapshots; outputs performance CSVs for analysis.
- **Introduce Sharpe‑ratio risk metric to Kraken‑bot reports** (Now, KRAKEN, code): Calculates from backtest returns; no external services.
- **Paper study of historical volatility clustering on BTC/USDT** (Now, KRAKEN, doc): Generates a markdown summary with plotted figures from stored data.
- **Add configurable fitness‑function weighting for multi‑objective optimization** (Now, KRAKEN, code): Allows users to tweak profit vs drawdown weighting in the paper optimizer.
- **Automate generation of backtest summary PDFs (paper‑only)** (Now, KRAKEN, toolchain): Uses LaTeX on the server; stores PDFs in Drive, no external network calls.
- **Write SEAL vs Skynet integration design doc** (Now, LANG, doc): Outlines how SEAL can call Skynet kernels for low‑level services.
- **Implement basic Language Server Protocol (LSP) stub for Skynet** (Next, LANG, toolchain): Provides syntax highlighting and go‑to‑definition for VSCode, testnet‑safe.
- **Add unit‑test harness for AI‑lang type‑checker edge cases** (Now, LANG, test): Covers nullable types and recursive generics; runs in CI only.
- **Write sample ERC‑20‑style token contract in AI‑lang for testnet deployment** (Next, SC, smart-contract): Deploys to local testnet, includes basic transfer and balance queries.
- **Add a code formatter for Recon language (paper‑only)** (Later, LANG, toolchain): Formats `.recon` files; runs locally, no external dependencies.
- **Decision on SEAL vs Skynet role separation or merge** (Next, LANG, doc): Determines language hierarchy and future integration work. (former ask-Ariel item; decide from research and report)
- **Choose official AI‑lang version (1.0 gated vs 1.1 closed‑loop)** (Next, LANG, doc): Affects safety gates and OS‑upgrade cycle; needs human policy. (former ask-Ariel item; decide from research and report)
- **Assign concrete purposes to the thirteen empty animal‑language folders** (Next, LANG, doc): Determines which new language projects to start; impacts roadmap. (former ask-Ariel item; decide from research and report)
- **Rename “Pengiun” folder to “Penguin” or keep typo** (Next, LANG, doc): Naming consistency decision. (former ask-Ariel item; decide from research and report)
- **Define purpose or rename “Satan” and “Skull” language placeholders** (Next, LANG, doc): Names may be problematic; need clarification. (former ask-Ariel item; decide from research and report)
- **Clarify the role of “Repcon” (merge of Recon+Reptilian or separate)** (Next, LANG, doc): Affects repository organization and future development. (former ask-Ariel item; decide from research and report)
- **Decide whether to keep Python folder as STEM library collection or develop a CIOS‑style Python language** (Next, LANG, doc): Overlap with potential “Snake” language; requires policy decision. (former ask-Ariel item; decide from research and report)

### 2026-W48
- **Add Bollinger‑Bands indicator to Krakenbot library** (Now, KRAKEN, code): Pure‑Python implementation, no external data sources, paper‑only backtest.
- **Walk‑forward backtest framework for Krakenbot strategies** (Now, KRAKEN, test): Adds dataset split logic and automated result aggregation; runs on testnet data snapshots.
- **Historical price‑impact study for Krakenbot position sizing** (Next, KRAKEN, research): Analyzes archived CSV data on t3.micro; produces a PDF report.
- **Refine Krakenbot fitness function with multi‑objective weighting** (Later, KRAKEN, code): Implements Pareto‑front optimization; unit‑tested on synthetic data only.
- **Draft SEAL Language Server Protocol (LSP) specification** (Now, LANG, doc): Defines JSON‑RPC methods, hover, diagnostics for SEAL 3.5; no code generation.
- **Implement Skynet memory‑management API stub (malloc/free) in C backend** (Next, M1, code): Adds header and stub functions; compiles on the t3.micro test harness.
- **Add test harness for SC testnet smart‑contract deployment (local VM)** (Now, SC, test): Spins up an in‑memory EVM‑like VM, runs a simple token contract; no real network.
- **Toolchain job – install TypeScript 5.4 compiler via allowed cios‑toolchain** (Now, TOOLCHAIN, toolchain): Updates CI workflow to use `~/cios/bin/cios-toolchain` for `npm i -g typescript@5.4`.
- **Write design doc for linear resource types (Move‑style) in CIOS contracts** (Later, FUTURE, doc): Explores syntax, type‑checker rules, and safety guarantees; paper‑only.
- **Merge SEAL and Skynet into a single language or keep them separate?** (Next, LANG, doc):
- **Promote AI lang 1.1.0 closed‑loop to official release or keep it parked?** (Next, LANG, doc):

### 2026-W48
- **Paper Kraken: Implement walk-forward backtest harness** (Now, KRAKEN, code): Build a paper-only backtest engine that simulates historical data without live orders or API keys.
- **Paper Kraken: Define fitness function for strategy evolution** (Now, KRAKEN, doc): Document the mathematical criteria for evaluating strategy performance in the paper-evolve loop.
- **Paper Kraken: Implement technical indicator library (SMA, EMA, RSI)** (Now, KRAKEN, code): Create pure-function indicators for paper backtesting, avoiding external dependencies or network calls.
- **Paper Kraken: History study of 2026-Q3 volatility patterns** (Now, KRAKEN, doc): Analyze historical paper data to identify volatility regimes for future strategy tuning.
- **Paper Kraken: Unit tests for risk module** (Now, KRAKEN, test): Write unit tests for the position sizing logic to ensure deterministic behavior in paper mode.
- **Skynet: Implement basic bytecode interpreter loop** (Now, M0, code): Extend the Skynet v0.1 interpreter to execute a minimal bytecode set for kernel bootstrapping.
- **SEAL: Add LSP server skeleton for syntax highlighting** (Next, LANG, code): Create a Language Server Protocol stub for SEAL to support editor integration without full IDE features.
- **AI Lang: Merge v0.1.1 compiler into 1.0 tree** (Now, LANG, build): Integrate the existing TypeScript compiler into the official 1.0 release branch, keeping human gates active.
- **Reptilian: Write test vectors for local chain consensus** (Next, SC, test): Generate deterministic test vectors for the local Reptilian node to verify consensus logic without networking.
- **CIOS OS: Define M1 memory management spec** (Next, M1, doc): Draft the specification for the kernel's memory allocator, focusing on paper-only design constraints.
- **Skynet: Implement freestanding C backend stub** (Later, M0, code): Create a minimal C backend for Skynet to allow compilation to native code, requiring a larger model for complexity.
- **SEAL: Add package manager CLI prototype** (Next, LANG, code): Build a command-line tool for managing SEAL packages, focusing on local file operations only.
- **AI Lang: Document closed-loop safety governor** (Now, LANG, doc): Write documentation explaining the safety gates in AI Lang 1.0 to clarify why 1.1 is parked.
- **Reptilian: Implement local node peer manager stub** (Later, SC, code): Create a stub for peer management in the local Reptilian node, ensuring no external network connections.
- **Define Web4 scope and requirements** (Next, LANG, doc): Web4 is currently research-only; a human decision is needed to define its scope before any implementation work can begin. (former ask-Ariel item; decide from research and report)
- **Merge AI Lang 1.1.0 closed-loop** (Next, LANG, doc): Version 1.1.0 removes human gates and safety governors; merging it requires explicit approval to bypass safety protocols. (former ask-Ariel item; decide from research and report)

### 2026-W48
- **Define Web4 scope and requirements** (Next, LANG, doc): Clarify the role and requirements of Web4.
- **Merge SEAL and Skynet into a single language or keep them separate?** (Next, LANG, doc): Decide on the future of SEAL and Skynet.
- **Decide whether to keep Python folder as STEM library collection or develop a CIOS-style Python language** (Next, LANG, doc): Choose between keeping the Python folder as a STEM library collection or developing a CIOS-style Python language.
- **Define purpose or rename “Satan” and “Skull” language placeholders** (Next, LANG, doc): Assign concrete purposes to the empty language folders.
- **Assign concrete purposes to the thirteen empty animal-language folders** (Next, LANG, doc): Decide on the purpose of the empty language folders.
- **Decide on SEAL vs Skynet role separation or merge** (Next, LANG, doc): Choose between separating the roles of SEAL and Skynet or merging them.
- **Decide whether to promote AI lang 1.1.0 closed-loop to official release** (Next, LANG, doc): Decide on the future of AI lang 1.1.0 closed-loop.
- **Empty language folders stay empty until Ariel says they are real projects** (Next, LANG, doc): No concrete purpose assigned. (former ask-Ariel item; decide from research and report)
- **OS editions, graphics, and a grok.com-capable browser (M11–M13) come later** (Next, LANG, doc): Not part of the current roadmap. (former ask-Ariel item; decide from research and report)
- **Web4 stays research-only until Ariel defines it** (Next, LANG, doc): Not part of the current roadmap. (former ask-Ariel item; decide from research and report)
- **Later OS milestones: ## M8. Users and permissions, ## M9. Package and update system, ## M10. Hardware drivers, ## M11. Graphics and compositor, ## M12. Web browser (port an existing engine; must run grok.com), ## M13. Editions, ## M-TOOLKIT: CIOS toolkit package (added 2026-11-28)** (Next, LANG, doc): Not part of the current roadmap. (former ask-Ariel item; decide from research and report)

### 2026-W48
- **Paper Kraken: Implement Monte Carlo simulation for drawdown risk** (Now, KRAKEN, code): Simulate 1000 random walk paths to estimate max drawdown distribution for paper strategies.
- **Paper Kraken: Add correlation matrix calculator for multi-asset paper portfolio** (Now, KRAKEN, code): Compute rolling correlation between BTC/ETH/USDT paper positions to assess diversification.
- **Paper Kraken: Generate volatility surface heatmap from historical data** (Now, KRAKEN, doc): Produce static PNG heatmap of implied vs realized volatility for paper analysis.
- **Paper Kraken: Implement Kelly Criterion optimizer for paper position sizing** (Now, KRAKEN, code): Calculate optimal bet size based on historical win rate and payoff ratio in paper mode.
- **Paper Kraken: Add slippage model simulator to backtest engine** (Now, KRAKEN, code): Inject variable slippage costs into paper backtests to reflect realistic execution.
- **Paper Kraken: Write report on 2026-Q4 paper strategy performance** (Now, KRAKEN, doc): Summarize PnL, Sharpe, and max drawdown for all paper strategies in Q4.
- **Skynet: Add unit tests for bytecode interpreter edge cases** (Now, M0, test): Test stack overflow, invalid opcodes, and memory access violations in Skynet interpreter.
- **SEAL: Implement basic regex engine for string matching** (Next, LANG, code): Add regex support to SEAL stdlib for pattern matching in hosted language.
- **AI Lang: Add type inference for lambda expressions** (Next, LANG, code): Extend AI Lang compiler to infer types for anonymous functions.
- **Reptilian: Add test vectors for local consensus fork resolution** (Next, SC, test): Create test cases for chain reorganization scenarios in local Reptilian node.
- **CIOS OS: Define M2 scheduler and SMP spec** (Next, M2, doc): Document requirements for multi-core scheduling and spinlock usage in CIOS OS.
- **Skynet: Implement basic garbage collector for heap memory** (Later, M1, code): Add mark-and-sweep GC to Skynet runtime for automatic memory management.
- **SEAL: Add JSON parser and serializer to stdlib** (Later, LANG, code): Implement JSON handling in SEAL for data interchange in hosted applications.
- **AI Lang: Add code coverage tool for Solidity generator** (Later, SC, toolchain): Measure test coverage for AI Lang generated Solidity contracts.
- **Reptilian: Implement local node RPC interface stub** (Later, SC, code): Add JSON-RPC endpoint for local Reptilian node control and querying.
- **Deploy testnet smart contract to public testnet** (Next, LANG, doc): Requires human decision on testnet selection and deployment parameters. (former ask-Ariel item; decide from research and report)

### 2026-W48
- **Define purpose or rename “Satan” and “Skull” language placeholders** (Next, LANG, doc): This task should be safe and not break any hard rules.
- **Assign concrete purposes to the thirteen empty animal-language folders** (Next, LANG, doc): This task should be safe and not break any hard rules.
- **Decide whether to keep Python folder as STEM library collection or develop a CIOS-style Python language** (Next, LANG, doc): This task should be safe and not break any hard rules.
- **Merge AI Lang 1.1.0 closed-loop** (Next, LANG, doc): This task should be safe and not break any hard rules.
- **Define Web4 scope and requirements** (Next, LANG, doc): This task should be safe and not break any hard rules.
- **Merge SEAL and Skynet into a single language or keep them separate?** (Next, LANG, doc): This task should be safe and not break any hard rules.
- **Merge SEAL and Skynet into a single language or keep them separate?** (Next, LANG, doc): This task breaks the hard rules since it involves merging multiple languages. (former ask-Ariel item; decide from research and report)
- **Decide whether to keep Python folder as STEM library collection or develop a CIOS-style Python language** (Next, LANG, doc): This task breaks the hard rules since it involves modifying the Python folder. (former ask-Ariel item; decide from research and report)

### 2026-W48
- **Add Calmar ratio calculation to Kraken‑bot fitness evaluation** (Now, KRAKEN, code): Paper‑only metric, runs on existing backtest data.
- **Implement Monte‑Carlo position‑sizing stress test for paper strategies** (Now, KRAKEN, test): Generates thousands of simulated equity curves on testnet data.
- **Create visual heat‑map report of strategy performance across rolling windows** (Now, KRAKEN, toolchain): Produces PNG/HTML heat‑maps from backtest results, paper‑only.
- **Add dynamic look‑back period optimizer to Kraken‑bot indicator pipeline** (Now, KRAKEN, code): Auto‑tunes SMA/EMA windows during walk‑forward evaluation.
- **Integrate paper‑only order‑book depth simulator into Kraken‑bot engine** (Now, KRAKEN, code): Simulates slippage from depth slices without real exchange calls.
- **Write research brief on volatility clustering effects on Kraken‑bot risk limits** (Now, KRAKEN, doc): Analyzes BTC/USDT Q3‑2026 data, paper‑only.
- **Draft formal specification for Skynet system‑call ABI (M1)** (Next, M1, doc): Defines register/stack conventions for future kernel work.
- **Implement unit tests for SEAL package‑manager CLI prototype** (Next, LANG, test): Validates install/remove flows on the test harness.
- **Add CI workflow step to lint AI‑lang generated TypeScript with allowed linter** (Next, TOOLCHAIN, toolchain): Uses `~/cios/bin/cios-toolchain` to install ESLint 9.x, runs on PRs.
- **Design doc for M2 scheduler fairness policy (priority vs round‑robin)** (Later, M2, doc): Provides policy options and metrics for upcoming scheduler work.
- **Prototype toolchain job to install Rust 1.73 via cios‑toolchain for Skynet builds** (Later, TOOLCHAIN, toolchain): Pulls official release checksum, stays within 2 GB tool budget.

### 2026-W48
- **Add adaptive volatility scaling to paper‑evolve risk module** (Now, KRAKEN, code): Paper‑only implementation of volatility‑based risk scaling for backtests.
- **Implement walk‑forward backtest with rolling window for multi‑strategy portfolio** (Now, KRAKEN, test): Paper‑only walk‑forward backtest harness for portfolio strategies.
- **Add custom Keltner Channel indicator to paper‑evolve indicator set** (Now, KRAKEN, code): Paper‑only Keltner Channel indicator for strategy evaluation.
- **Write paper‑only backtest report generator using Markdown** (Now, KRAKEN, toolchain): Generates Markdown reports from backtest results, no external secrets.
- **Add paper‑only position sizing based on Kelly criterion** (Now, KRAKEN, code): Paper‑only Kelly‑criterion sizing for simulated trades.
- **Create paper‑only historical volatility clustering analysis script** (Now, KRAKEN, doc):

### 2026-W48
- **Krakenbot: Implement walk-forward backtest harness for paper strategy** (Now, KRAKEN, code): Paper-only
- **Krakenbot: Define fitness function for strategy evolution** (Now, KRAKEN, doc): Paper-only
- **AI lang: Merge v0.1.1 compiler into 1.0 tree** (Next, LANG, build): Still with human gates on
- **Skynet: Implement basic bytecode interpreter loop** (Now, M0, code):
- **SEAL: Add package manager for hosted language** (Next, LANG, code):
- **Merge SEAL and Skynet into a single language** (Next, LANG, doc): Merge into a single language or keep them separate? (former ask-Ariel item; decide from research and report)
- **Define Web4 scope and requirements** (Next, LANG, doc): Web4 scope and requirements (former ask-Ariel item; decide from research and report)

### 2026-W48
- **Paper Kraken: Implement drawdown-based circuit breaker in risk module** (Now, KRAKEN, code): Add logic to halt paper trading if drawdown exceeds threshold, ensuring no live orders are triggered.
- **Paper Kraken: Generate synthetic volatility regime dataset for backtesting** (Now, KRAKEN, code): Create a script to generate synthetic price data with varying volatility regimes for robustness testing.
- **Paper Kraken: Add max consecutive loss limit to paper evolve fitness** (Now, KRAKEN, code): Penalize strategies that exceed a configurable number of consecutive losing trades in the fitness score.
- **Paper Kraken: Implement slippage model simulation in backtest engine** (Now, KRAKEN, code): Add configurable slippage parameters to the paper backtest engine to simulate realistic execution costs.
- **Paper Kraken: Write unit tests for drawdown circuit breaker logic** (Now, KRAKEN, test): Verify that the circuit breaker correctly halts paper trading when drawdown limits are breached.
- **Paper Kraken: Analyze impact of slippage on strategy profitability** (Now, KRAKEN, doc): Document how varying slippage assumptions affect the reported Sharpe ratio and profit of paper strategies.
- **Skynet: Add unit tests for bytecode interpreter loop** (Now, M0, test): Create host-testable unit tests to verify the correctness of the Skynet bytecode interpreter execution.
- **SEAL: Implement basic syntax highlighting rules for LSP** (Next, LANG, code): Define tokenization rules for the SEAL language to support basic syntax highlighting in the LSP stub.
- **AI Lang: Add type inference tests for closed-loop safety governor** (Next, LANG, test): Write tests to ensure the AI Lang type checker correctly infers types under closed-loop safety constraints.
- **Reptilian: Add test vectors for local chain consensus edge cases** (Next, SC, test): Generate test vectors for consensus algorithm edge cases to validate local chain implementation.
- **CIOS OS: Draft M2 scheduler and SMP design spec** (Next, M2, doc): Write a design document outlining the approach for implementing a scheduler and SMP support in the CIOS OS.
- **Skynet: Implement basic memory allocation stub for M1** (Later, M1, code): Develop a basic memory allocation mechanism in Skynet to support the M1 memory management milestone.
- **SEAL: Add basic error reporting to package manager CLI** (Later, LANG, code): Enhance the SEAL package manager CLI to provide clear error messages for common failure scenarios.
- **AI Lang: Document type inference rules for closed-loop mode** (Later, LANG, doc): Write documentation explaining how type inference works in the AI Lang closed-loop safety governor.
- **Reptilian: Implement basic peer discovery stub for local network** (Later, SC, code): Create a stub for peer discovery in the Reptilian local node to support future network testing.
- **Deploy testnet smart contract to public testnet** (Next, LANG, doc): Deploying to a public testnet requires network access and potential interaction with external services, which is outside the scope of paper/testnet-only work. (former ask-Ariel item; decide from research and report)

### 2026-W48
- **Paper Kraken: Implement drawdown-based circuit breaker in risk module** (Now, KRAKEN, code): Add logic to halt paper trading if drawdown exceeds threshold, ensuring no live orders are triggered.
- **Paper Kraken: Generate synthetic volatility regime dataset for backtesting** (Now, KRAKEN, code): Create a script to generate synthetic price data with varying volatility clusters to test strategy robustness.
- **Paper Kraken: Add max consecutive loss limit to paper evolve fitness** (Now, KRAKEN, code): Penalize strategies with high consecutive loss streaks in the fitness function to improve risk profile.
- **Paper Kraken: Implement rolling Sharpe ratio calculation for paper reports** (Now, KRAKEN, code): Add a utility to compute rolling Sharpe ratios over configurable windows for paper strategy evaluation.
- **Paper Kraken: Add unit tests for ATR trailing stop logic** (Now, KRAKEN, test): Verify that the ATR-based trailing stop simulator correctly adjusts stops based on volatility.
- **Paper Kraken: Analyze historical slippage impact on paper PnL** (Now, KRAKEN, doc): Study how simulated slippage affects paper trading results to refine backtest accuracy.
- **Paper Kraken: Implement cooldown period after consecutive losses** (Now, KRAKEN, code): Add a timer to pause paper trading after N consecutive losses to prevent overtrading in bad regimes.
- **Skynet: Add basic exception handling mechanism to bytecode interpreter** (Next, M0, code): Implement try/catch-like semantics in the Skynet bytecode interpreter for robust kernel execution.
- **SEAL: Implement basic string manipulation functions in stdlib** (Next, LANG, code): Add common string operations (concat, split, trim) to the SEAL standard library for easier development.
- **AI Lang: Add type inference for simple variable assignments** (Next, LANG, code): Enhance the AI Lang compiler to infer types for variables without explicit annotations in simple cases.
- **Reptilian: Add test vectors for local chain block validation** (Next, SC, test): Create test cases to verify that the local chain correctly validates block headers and transactions.
- **CIOS OS: Define M2 scheduler and SMP requirements** (Next, M2, doc): Draft the specification for the scheduler and symmetric multiprocessing support in the CIOS OS.
- **Skynet: Add memory allocation tracking to kernel** (Later, M1, code): Implement detailed tracking of memory allocations and deallocations to detect leaks in the kernel.
- **SEAL: Add basic file I/O functions to stdlib** (Later, LANG, code): Implement read/write functions for files in the SEAL standard library, using the host OS for actual I/O.
- **Deploy testnet SC to public testnet** (Next, LANG, doc): Requires human decision on testnet selection and deployment parameters; automated deployment may violate safety constraints if not carefully reviewed. (former ask-Ariel item; decide from research and report)

### 2026-W48
- **Paper Kraken: Implement drawdown-based circuit breaker in risk module** (Now, KRAKEN, code): Add logic to halt paper trading if drawdown exceeds threshold, ensuring no live orders are triggered.
- **Paper Kraken: Generate synthetic volatility regime dataset for backtesting** (Now, KRAKEN, code): Create a script to generate synthetic price data with varying volatility clusters for robustness testing.
- **Paper Kraken: Add max consecutive loss limit to paper evolve fitness** (Now, KRAKEN, code): Penalize strategies that exceed a set number of consecutive losses in the paper simulation.
- **Paper Kraken: Document risk management parameters for paper dashboard** (Now, KRAKEN, doc): Write documentation explaining the meaning and defaults of risk parameters in paper_dashboard.json.
- **Paper Kraken: Add unit tests for drawdown circuit breaker** (Now, KRAKEN, test): Write unit tests to verify the circuit breaker triggers correctly under simulated drawdowns.
- **Skynet: Add unit tests for bytecode interpreter edge cases** (Next, M0, test): Create test cases for invalid opcodes and memory access violations in the Skynet bytecode interpreter.
- **SEAL: Implement basic syntax highlighting rules for LSP** (Next, LANG, code): Define regex patterns for keywords, strings, and comments in SEAL for the LSP server.
- **AI Lang: Add test vectors for Solidity generator vesting template** (Next, SC, test): Create test inputs and expected outputs for the vesting contract generator in AI Lang.
- **Reptilian: Add test vectors for local chain block validation** (Next, SC, test): Write test cases for block header validation logic in the Reptilian local chain.
- **CIOS OS: Draft M3 system call ABI specification** (Next, M3, doc): Define the interface and error codes for basic system calls in the CIOS OS kernel.
- **Skynet: Implement basic memory allocation for bytecode interpreter** (Later, M0, code): Add a simple heap allocator for the Skynet bytecode interpreter to support dynamic data structures.
- **SEAL: Add error reporting to LSP server** (Later, LANG, code): Implement diagnostic messages for syntax errors in the SEAL LSP server.
- **AI Lang: Document Solidity generator usage and limitations** (Later, SC, doc): Write user documentation for the AI Lang Solidity generator, including supported features.
- **Reptilian: Add logging to local chain consensus module** (Later, SC, code): Add debug logging to the Reptilian local chain consensus logic for easier troubleshooting.
- **Deploy testnet SC to public testnet** (Next, LANG, doc): Requires human decision on testnet selection and deployment details; not fully automated. (former ask-Ariel item; decide from research and report)

### 2026-W48
- **Paper Kraken: Implement drawdown-based circuit breaker in risk module** (Now, KRAKEN, code): Add logic to halt paper trading if drawdown exceeds threshold, ensuring no live orders are triggered.
- **Paper Kraken: Generate volatility clustering heatmap for 2026-Q3** (Now, KRAKEN, doc): Create a static visual report of volatility patterns from historical paper data for research insights.
- **Paper Kraken: Add Monte Carlo simulation for strategy robustness** (Now, KRAKEN, code): Implement stochastic simulation of price paths to test strategy stability under random market shocks.
- **Paper Kraken: Unit tests for drawdown circuit breaker** (Now, KRAKEN, test): Verify that the circuit breaker triggers correctly under simulated drawdown scenarios.
- **Paper Kraken: Optimize backtest data loading for memory efficiency** (Now, KRAKEN, code): Refactor data loading to use streaming or chunking to stay within t3.micro RAM limits.
- **Skynet: Add unit tests for bytecode interpreter edge cases** (Now, M0, test): Ensure the bytecode interpreter handles invalid opcodes and stack overflows safely.
- **SEAL: Implement basic syntax highlighting rules for LSP** (Next, LANG, code): Define token patterns for SEAL keywords and types to support editor integration.
- **AI Lang: Add test vectors for Solidity generator vesting logic** (Next, SC, test): Create input/output pairs to verify the generated vesting contract logic is correct.
- **Reptilian: Document local chain consensus test vectors** (Next, SC, doc): Write a guide explaining how to run and interpret the local consensus test results.
- **CIOS OS: Draft M2 scheduler design spec** (Next, M2, doc): Outline the scheduling algorithm and context switching mechanism for SMP support.
- **Skynet: Implement basic memory allocator for kernel** (Later, M1, code): Develop a simple buddy or slab allocator for kernel memory management.
- **SEAL: Add basic error reporting to compiler** (Later, LANG, code): Enhance the compiler to provide clear error messages for common syntax mistakes.
- **AI Lang: Document closed-loop safety governor limits** (Later, LANG, doc): Specify the maximum resource usage and execution time limits for the closed-loop system.
- **Reptilian: Add basic logging to local node peer manager** (Later, SC, code): Implement simple log statements to track peer connection and disconnection events.
- **CIOS OS: Define M3 system call ABI spec** (Later, M3, doc): Define the interface between userland and kernel for system calls.

### 2026-W48
- **Paper Kraken: Implement Monte Carlo simulation for drawdown risk** (Now, KRAKEN, code): Simulate 1000 random walk paths to estimate max drawdown distribution for paper strategies.
- **Paper Kraken: Add volatility-adjusted position sizing logic** (Now, KRAKEN, code): Adjust paper position size inversely proportional to recent ATR to stabilize risk exposure.
- **Paper Kraken: Generate historical slippage impact report** (Now, KRAKEN, doc): Analyze historical order book depth to estimate realistic slippage for paper backtests.
- **Paper Kraken: Implement correlation matrix for multi-asset paper portfolio** (Now, KRAKEN, code): Calculate rolling correlation between BTC/ETH/USDT to diversify paper portfolio risk.
- **Paper Kraken: Add regime-aware stop-loss adjustment** (Now, KRAKEN, code): Tighten stop-losses in high-volatility regimes and loosen in low-volatility regimes.
- **Paper Kraken: Validate fitness function against known optimal strategies** (Now, KRAKEN, test): Ensure the evolve fitness function correctly ranks known good strategies above random noise.
- **Skynet: Add unit tests for bytecode interpreter edge cases** (Now, M0, test): Test stack overflow, invalid opcodes, and memory access violations in the interpreter.
- **SEAL: Implement basic syntax highlighting rules for LSP** (Next, LANG, code): Define token types and regex patterns for SEAL keywords and literals for LSP support.
- **AI Lang: Add type inference tests for generic functions** (Next, LANG, test): Verify that the type checker correctly infers types for generic function calls.
- **Reptilian: Write test vectors for local chain block validation** (Next, SC, test): Create known good/bad block hashes to validate local chain consensus logic.
- **CIOS OS: Define M2 scheduler priority levels spec** (Next, M2, doc): Document priority levels and preemption rules for the upcoming SMP scheduler.
- **Skynet: Implement basic memory allocator for user space** (Later, M1, code): Implement a simple buddy allocator for user-space memory management.
- **SEAL: Add error reporting integration with LSP diagnostics** (Later, LANG, code): Map compiler errors to LSP diagnostic messages for better IDE integration.
- **AI Lang: Document Solidity generator safety constraints** (Later, SC, doc): List all safety checks performed by the Solidity generator to prevent common vulnerabilities.
- **Reptilian: Implement local node peer discovery stub** (Later, SC, code): Create a stub for peer discovery that only works in local testnet environment.
- **Deploy testnet contract to public testnet** (Next, LANG, doc): Requires human decision on testnet selection and gas costs, even if testnet. (former ask-Ariel item; decide from research and report)

### 2026-W48
- **Paper Kraken: Implement drawdown-based circuit breaker in risk module** (Now, KRAKEN, code): Add logic to halt paper trading if drawdown exceeds threshold, ensuring no live orders are triggered.
- **Paper Kraken: Generate synthetic volatility regime dataset for backtesting** (Now, KRAKEN, test): Create a deterministic synthetic data generator to test strategy robustness under varying volatility without live data.
- **Paper Kraken: Add slippage model to paper execution engine** (Now, KRAKEN, code): Simulate market impact on paper fills to improve backtest realism, strictly paper-only.
- **Paper Kraken: Unit tests for ATR trailing stop edge cases** (Now, KRAKEN, test): Verify stop logic handles zero volatility and extreme spikes correctly in the paper simulator.
- **Paper Kraken: Document fitness function weighting parameters** (Now, KRAKEN, doc): Create a reference doc explaining how multi-objective weights affect paper evolve outcomes.
- **Skynet: Add unit tests for bytecode interpreter loop** (Now, M0, test): Ensure the interpreter correctly handles basic arithmetic and control flow in a host-testable environment.
- **SEAL: Implement basic syntax highlighting rules for LSP** (Next, LANG, code): Define tokenization rules for the LSP stub to support IDE integration, paper-only.
- **AI Lang: Add test vectors for Solidity generator vesting template** (Next, SC, test): Verify generated vesting contracts compile and pass basic static analysis on testnet.
- **Reptilian: Write test vectors for local chain consensus** (Next, SC, test): Create deterministic test cases for local consensus logic, no network interaction.
- **CIOS OS: Draft M3 system call ABI specification** (Next, M3, doc): Define the interface between userland and kernel for basic syscalls, paper-only.
- **Skynet: Implement memory management module stub** (Later, M1, code): Create a basic memory allocator interface for the kernel, to be tested in isolation.
- **SEAL: Add TCP socket support prototype** (Later, LANG, code): Implement a minimal TCP stack for the SEAL language, paper-only testing.
- **AI Lang: Add linter for TypeScript code** (Later, LANG, toolchain): Integrate a basic linter into the AI Lang toolchain for code quality checks.
- **Recon: Add network scanner for lab environment** (Later, LANG, code): Implement a safe, isolated network scanner for the Recon language, no external network access.
- **CIOS OS: Define M4 VFS and file system design** (Later, M4, doc): Draft the virtual file system architecture for the CIOS OS, paper-only.
- **Deploy testnet smart contract to public testnet** (Next, LANG, doc): Requires human decision on testnet selection and deployment parameters; automated deployment is not permitted without explicit approval. (former ask-Ariel item; decide from research and report)

### 2026-W49
- **Add Monte Carlo VaR simulation to paper risk module** (Now, KRAKEN, code):

### 2026-W49
- **Paper Kraken: Implement Kalman filter for dynamic volatility estimation** (Now, KRAKEN, code): Add state-space model to paper evolve to adaptively estimate volatility without live data.
- **Paper Kraken: Generate drawdown analysis report for 2026-Q3** (Now, KRAKEN, doc): Analyze historical paper trading logs to identify max drawdown periods and recovery times.
- **Paper Kraken: Add Monte Carlo simulation for position sizing** (Now, KRAKEN, code): Implement stochastic simulation to stress-test paper strategy risk limits under random market shocks.
- **Paper Kraken: Unit tests for Kalman filter convergence** (Now, KRAKEN, test): Verify filter stability and convergence properties using synthetic volatility data.
- **Paper Kraken: Document risk-adjusted return metrics** (Now, KRAKEN, doc): Define formulas for Sharpe, Sortino, and Calmar ratios used in paper evolve fitness.
- **Skynet: Add static analysis pass for memory safety** (Next, M0, toolchain): Implement linter to detect potential buffer overflows in Skynet kernel code.
- **SEAL: Implement basic type inference for expressions** (Next, LANG, code): Add type checker logic to SEAL compiler to reduce runtime errors in hosted code.
- **AI Lang: Add test vectors for Solidity generator** (Next, SC, test): Create input/output pairs to verify Solidity code generation correctness.
- **Reptilian: Write spec for local consensus test vectors** (Next, SC, doc): Define expected outcomes for local chain consensus tests to guide implementation.
- **CIOS OS: Draft M3 system call ABI spec** (Next, M3, doc): Define interface between userland and kernel for system calls in CIOS OS.
- **Skynet: Implement basic garbage collection stub** (Later, M1, code): Add reference counting or mark-and-sweep stub to Skynet memory manager.
- **SEAL: Add code formatter for SEAL language** (Later, LANG, toolchain): Implement AST-based formatter to standardize SEAL code style.
- **Deploy testnet SC to live network** (Next, LANG, doc): Breaks hard rule against live network deploy; requires human approval for testnet deployment strategy. (former ask-Ariel item; decide from research and report)

### 2026-W49
- **Krakenbot: Add paper-only drawdown duration and recovery-time metrics to paper-evolve reports** (Now, KRAKEN, code): Computes metrics from simulated paper equity curves only; no live orders or exchange credentials.
- **Krakenbot: Implement paper-only Monte Carlo trade-order shuffle robustness test** (Now, KRAKEN, test): Shuffles simulated paper trade sequences to report fitness variance; no live market access.
- **Krakenbot: Add paper-only funding-rate and borrow-cost sensitivity table to backtest summaries** (Now, KRAKEN, doc): Documents simulated cost assumptions and sensitivity ranges for paper backtests only.
- **Krakenbot: Implement paper-only cooldown and max-consecutive-loss circuit breaker in strategy simulator** (Now, KRAKEN, code): Applies simulated risk pauses to paper strategy runs; never sends orders.
- **Krakenbot: Add VWAP indicator to paper indicator library** (Now, KRAKEN, code): Adds a paper-only volume-weighted average price calculation for backtests.
- **Krakenbot: Write paper-evolve reproducibility checklist and seed manifest** (Now, KRAKEN, doc): Captures seeds, data snapshots, and config hashes for repeatable paper experiments only.
- **Skynet: Add golden-file test for kernel-shaped journal syscall stub formatting** (Now, LANG, test): Tests existing stub output only; no kernel execution or privileged syscalls.
- **CIOS OS: Add host unit tests for boot memory map parser edge cases** (Now, M0, test): Runs parser tests in a host harness with synthetic memory maps; no hardware access.
- **SEAL: Add stdlib logging conformance test vectors** (Now, LANG, test): Validates logging format against the documented CIOS journal hook using local fixtures.
- **Skynet: Implement bytecode verifier for stack-depth and jump-target checks** (Next, M0, code): Adds a static verifier for paper/test kernels; run on remotes or T4, not alongside evolve on t3.micro.
- **CIOS OS: Draft M1 page-fault accounting counter spec** (Next, M1, doc): Specifies counters and trace fields for lab kernels only; no live deployment.

### 2026-W49
- **Implement GARCH(1,1) volatility estimator for paper risk module** (Now, KRAKEN, code): Paper-only implementation to improve dynamic position sizing accuracy.
- **Add Monte Carlo simulation harness for drawdown analysis** (Now, KRAKEN, test): Simulates 1000 paths to validate max drawdown limits in paper mode.
- **Create paper-only liquidity impact model for slippage estimation** (Now, KRAKEN, code): Estimates slippage based on order size vs recent volume, no live data.
- **Implement Kalman filter for trend detection in paper evolve** (Now, KRAKEN, code): Adds adaptive trend filtering to reduce false signals in backtests.
- **Add unit tests for GARCH volatility estimator edge cases** (Now, KRAKEN, test): Validates estimator stability with zero-variance and spike inputs.
- **Draft M3 System Call ABI specification for Skynet** (Next, M3, doc): Defines syscall numbers and argument passing conventions for kernel.
- **Implement basic VFS node structure in Skynet kernel** (Next, M4, code): Creates in-memory VFS tree structure for file system abstraction.
- **Add type inference tests for AI lang compiler** (Next, LANG, test): Verifies type inference logic for complex generic expressions.
- **Create SEAL package manifest schema validator** (Next, LANG, toolchain): Validates package.json-like manifests for SEAL language packages.
- **Implement testnet-only ERC-20 transfer function in AI lang** (Next, SC, smart-contract): Generates Solidity for basic transfer logic, testnet deployment only.
- **Add Skynet kernel panic handler with stack dump** (Later, M0, code): Captures register state and memory map on kernel faults for debugging.
- **Draft Reptilian local consensus test vector suite** (Later, SC, test): Defines expected outputs for local chain block validation tests.

### 2026-W49
- **Add MACD indicator to paper Krakenbot library** (Now, KRAKEN, code): Paper-only addition of MACD calculation for evolve fitness.
- **Implement Monte Carlo simulation module for paper strategy robustness** (Now, KRAKEN, code): Paper-only Monte Carlo runs on historical BTC/USDT data.
- **Add maximum drawdown penalty term to paper evolve fitness** (Now, KRAKEN, code): Extend existing fitness with drawdown metric, paper only.
- **Paper study of overnight gap risk on Kraken historical feeds** (Now, KRAKEN, doc): Analysis report using public test data, no live feeds.
- **Build equity curve generator for paper backtest reports** (Now, KRAKEN, code): Output PNG/CSV equity curves from paper walk-forward results.
- **Draft M3 syscall ABI specification for CIOS kernel** (Now, M3, doc): Paper design doc for testnet-compatible syscall interface.
- **Add basic VFS stub interface to Skynet language source** (Next, M4, code): Implementable VFS layer stub for later OS milestones, test only.
- **Write unit tests for AI-lang type checker on testnet ERC20 patterns** (Now, SC, test): Local VM tests for sample contracts, no deployment.
- **Extend SEAL stdlib with journal hook unit tests** (Next, LANG, test): Host-runnable tests matching existing SEAL style.
- **Implement local VM test harness for Reptilian consensus vectors** (Later, SC, test): Paper test vectors only, stays under t3.micro limits.

### 2026-W49
- **Implement MACD divergence detector for paper krakenbot** (Now, KRAKEN, code): Add logic to detect bullish/bearish divergence in paper-only backtests.
- **Add drawdown limit breaker to paper evolve fitness** (Now, KRAKEN, code): Penalize strategies exceeding max drawdown threshold in paper simulations.
- **Generate synthetic volatility regime dataset for paper testing** (Now, KRAKEN, test): Create deterministic synthetic data to test regime detection robustness.
- **Document paper-only risk management parameters** (Now, KRAKEN, doc): Define standard risk limits for paper trading experiments.
- **Add unit tests for Skynet syscall argument validation** (Now, M0, test): Verify syscall stubs reject invalid arguments safely in host tests.
- **Implement basic type checker for AI lang** (Next, LANG, code): Build core type inference logic for the AI language compiler.
- **Add formatter for SEAL language** (Next, LANG, toolchain): Create consistent code formatting rules for SEAL source files.
- **Draft M3 system call ABI specification** (Next, M3, doc): Define interface between userland and kernel syscalls.
- **Implement testnet-only ERC-20 mint function** (Now, SC, smart-contract): Add mint capability restricted to testnet deployment only.
- **Add linter rules for Reptilian consensus logic** (Later, LANG, toolchain): Detect common errors in consensus algorithm implementations.
- **Create paper-only backtest report template** (Now, KRAKEN, doc): Standardize output format for paper trading performance metrics.
- **Implement memory allocation tracker for Skynet** (Later, M1, code): Add instrumentation to track memory usage in kernel modules.
- **Add unit tests for SEAL package manager** (Next, LANG, test): Verify package resolution and installation logic in host environment.
- **Document AI lang closed-loop safety constraints** (Now, LANG, doc): Define safety boundaries for automated code generation.
- **Implement paper-only position sizing calculator** (Now, KRAKEN, code): Calculate optimal position sizes based on paper account equity.

### 2026-W49
- **Add VWAP and volume profile indicators to paper strategy library** (Now, KRAKEN, code): Implement volume-weighted average price and rolling volume profile metrics for paper strategy signals.
- **Implement Calmar ratio and maximum drawdown duration in paper evolve fitness** (Now, KRAKEN, code): Extend the paper fitness module to penalize extended drawdown periods and calculate Calmar ratio.
- **Paper study of slippage modeling under synthetic order book depth** (Now, KRAKEN, doc): Document synthetic liquidity curves and simulated fill models for paper execution without live connections.
- **Add negative-confluence signal veto module for paper bot** (Now, KRAKEN, code): Implement an indicator veto rule matrix to suppress trade entries during contradictory market signals.
- **Unit test suite for paper walk-forward rolling window bounds checking** (Now, KRAKEN, test): Verify edge cases for start/end index slicing and lookahead bias prevention in backtest windows.
- **SEAL stdlib: implement zero-allocation string slice utilities** (Now, LANG, code): Provide basic string slice parsing in SEAL standard library with no heap overhead for low-memory targets.
- **Skynet OS: implement serial COM1 ring buffer for early kernel logging** (Now, M0, code): Add a simple circular buffer for early boot log collection before full tty initialization.
- **AI lang: add static checks for uninitialized storage slots in testnet contracts** (Now, SC, code): Enhance the contract generator to emit compile-time warnings when storage slots lack default values.
- **CIOS OS: write system call calling convention specification for M3** (Next, M3, doc): Specify register usage and error code mappings for future userland system calls.
- **Recon: implement unit test suite for lexer numeric literal parsing** (Now, LANG, test): Add unit tests validating hex, binary, and integer literal parsing in the Recon reference runner.
