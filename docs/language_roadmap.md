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
- 2026-12-07 (2026-W50): accepted 23 item(s). From /root/cios/out/roadmap_proposals/2026-W50.md.
- 2026-12-07 (2026-W50): accepted 23 item(s). From /root/cios/out/roadmap_proposals/2026-W50.md.
- 2026-12-07 (2026-W50): accepted 22 item(s). From /root/cios/out/roadmap_proposals/2026-W50.md.
- 2026-12-07 (2026-W50): accepted 21 item(s). From /root/cios/out/roadmap_proposals/2026-W50.md.
- 2026-12-07 (2026-W50): accepted 24 item(s). From /root/cios/out/roadmap_proposals/2026-W50.md.
- 2026-12-07 (2026-W50): accepted 25 item(s). From /root/cios/out/roadmap_proposals/2026-W50.md.
- 2026-12-07 (2026-W50): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W50.md.
- 2026-12-06 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 22 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 21 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 24 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 25 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 24 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 28 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 23 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 24 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 23 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 22 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 23 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 24 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 24 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 25 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 24 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 25 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 27 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 25 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 24 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 25 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 24 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 24 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 24 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-06 (2026-W49): accepted 25 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-05 (2026-W49): accepted 24 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-05 (2026-W49): accepted 28 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-05 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-05 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-05 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-05 (2026-W49): accepted 27 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-05 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-05 (2026-W49): accepted 28 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-05 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-05 (2026-W49): accepted 27 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-05 (2026-W49): accepted 27 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-05 (2026-W49): accepted 28 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-05 (2026-W49): accepted 27 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-05 (2026-W49): accepted 28 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-04 (2026-W49): accepted 25 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-04 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-03 (2026-W49): accepted 28 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-03 (2026-W49): accepted 28 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-03 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-03 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-03 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-03 (2026-W49): accepted 27 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-03 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-03 (2026-W49): accepted 27 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-03 (2026-W49): accepted 26 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-03 (2026-W49): accepted 8 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-02 (2026-W49): accepted 10 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-02 (2026-W49): accepted 10 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-02 (2026-W49): accepted 8 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-02 (2026-W49): accepted 10 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-02 (2026-W49): accepted 9 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-02 (2026-W49): accepted 10 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-02 (2026-W49): accepted 11 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-02 (2026-W49): accepted 8 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-02 (2026-W49): accepted 10 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-02 (2026-W49): accepted 11 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-02 (2026-W49): accepted 10 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-02 (2026-W49): accepted 11 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-02 (2026-W49): accepted 12 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
- 2026-12-01 (2026-W49): accepted 12 item(s). From /root/cios/out/roadmap_proposals/2026-W49.md.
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

### 2026-W49
- **Monte Carlo drawdown simulation for paper portfolio** (Now, KRAKEN, code): Generates statistical drawdown curves on backtest results (paper‑only).
- **Kelly‑criterion position sizing calculator for paper krakenbot** (Now, KRAKEN, code): Computes optimal fractional exposure per trade using Kelly formula on simulated equity curves.
- **Visual heatmap of indicator correlations for paper strategies** (Now, KRAKEN, toolchain): Produces PNG/HTML heatmaps from backtest indicator data for research reports.
- **Automated hyper‑parameter sweep framework for paper strategy optimization** (Now, KRAKEN, test): Runs grid‑search over indicator windows and thresholds, records fitness scores.
- **Documentation of backtest result interpretation guidelines (paper)** (Now, KRAKEN, doc): Provides a concise guide on reading Sharpe, Sortino, drawdown, and regime metrics.
- **Multi‑timeframe signal aggregation support in paper krakenbot** (Now, KRAKEN, code): Allows a strategy to combine signals from daily and 4‑hour windows in backtests.
- **SEAL stdlib logging backend for CIOS journal hook** (Now, LANG, code): Implements the logging API used by SEAL to write structured entries to the CIOS journal.
- **Unit‑test suite for Skynet memory‑management API (malloc/free)** (Next, M1, test): Validates allocation, deallocation, and leak detection in the Skynet kernel memory stub.
- **Design doc for CIOS OS scheduler SMP policy** (Next, M2, doc): Specifies priority inheritance and CPU‑affinity rules for future SMP support.
- **Toolchain job – install Rust 1.74 via allowed cios‑toolchain** (Now, TOOLCHAIN, toolchain): Adds a reproducible Rust compiler install script respecting the 2 GB tool budget.
- **ERC‑721 reference contract template for testnet verification** (Now, SC, smart‑contract): Minimal NFT contract compiled and exercised on the local EVM test harness.
- **Research paper on macro‑news impact on BTC volatility (paper‑only)** (Later, FUTURE, doc): Analyzes historical news events vs. BTC price swings to inform future risk models.

### 2026-W49
- **Add Stochastic oscillator indicator to paper krakenbot library** (Now, KRAKEN, code): Paper-only indicator addition for evolve fitness; no live data or orders.
- **Paper study of BTC/USDT volume profile clustering in 2026-Q4** (Now, KRAKEN, doc): Historical analysis report only; stays within paper krakenbot scope.
- **Implement Calmar ratio in paper-evolve multi-objective fitness** (Now, KRAKEN, code): Extends existing fitness weighting; paper backtests only.
- **Add session-based volatility filter to paper krakenbot strategy simulator** (Now, KRAKEN, code): Regime-aware filter for walk-forward tests; fully paper/testnet.
- **History study of overnight gap risk on major pairs for paper sizing** (Now, KRAKEN, doc): Generates summary report from archived data; no execution.
- **ENGRES C5: Reptilian sparse tensor support (COO format, matvec)** (Now, ENGRES, code): Numerics capability in Reptilian; exercises linalg for engineering apps.
- **ENGRES C6: Skynet fixed-point simulation stepper with dimensional checks** (Now, ENGRES, code): Simulation stepping + units; writes gap report for missing HDL features.
- **Skynet: Add compile-time constant folding pass to bytecode frontend** (Now, M0, code): Small language improvement; testable on host without inference.
- **Write minimal HDL netlist emitter stub in AI lang for testnet EDA** (Next, ENGRES, code): Engineering application exercising AI lang generator; paper EDA only.
- **Draft test vectors for SEAL stdlib linear algebra accuracy** (Now, LANG, test): Matches existing test style; supports future ENGRES numerics work.
- **Add local-VM test harness entry for AI-lang ERC-20 template** (Now, SC, test): Extends existing SC test chain; testnet VM only, no deploy.
- **Document CIOS journal hook contract for engineering experiment logs** (Later, ENGRES, doc): Research slice supporting dataset tooling in CIOS languages.

### 2026-W49
- **Add MACD crossover signals to paper krakenbot indicator library** (Now, KRAKEN, code): Paper-only extension of existing indicator set for evolve fitness.
- **Implement Monte Carlo path simulation for paper strategy robustness** (Now, KRAKEN, test): Paper-only backtest augmentation using historical volatility draws.
- **Paper study of BTC/ETH cross-asset volatility spillovers 2025-2026** (Now, KRAKEN, doc): Historical analysis report only, no live data feeds.
- **Extend paper evolve fitness with transaction-cost drag modeling** (Now, KRAKEN, code): Paper-only cost simulation inside existing walk-forward harness.
- **Add maximum drawdown duration metric to paper risk reports** (Now, KRAKEN, code): Paper-only addition to krakenbot reporting pipeline.
- **History study of weekend gap effects on paper position sizing** (Now, KRAKEN, doc): Pure historical review using archived testnet-style data.
- **ENGRES A6: Multi-body dynamics simulator in Reptilian (constraints, integrators)** (Now, ENGRES, code): Engineering app exercising Reptilian numerics and linalg features.
- **ENGRES B1: SPICE-style circuit simulator in SEAL (AC/DC, netlist IR)** (Now, ENGRES, code): Engineering application naming SEAL bit-vector and netlist capabilities.
- **Add unit-test coverage for AI lang compile-time dimension checker** (Next, LANG, test): Paper-only test expansion for existing units feature.
- **ENGRES C11: Experiment manifest versioning tool in Skynet** (Next, ENGRES, code): Dataset tooling app naming Skynet experiment manifest feature.
- **Draft OS M3 syscall ABI specification document** (Later, M3, doc): Research-only design slice for future kernel work.

### 2026-W49
- **Add MACD indicator library module to paper krakenbot** (Now, KRAKEN, code): paper-only extension of existing indicator work
- **Paper study of 2026 market regime shifts using ADX and volume** (Now, KRAKEN, doc): historical analysis safe for paper evolve
- **Implement multi-objective Pareto front selection in paper evolve fitness** (Now, KRAKEN, code): extends existing fitness weighting
- **Add maximum drawdown constraint checker to paper position sizing tests** (Now, KRAKEN, test): paper risk module enhancement
- **Walk-forward optimization with genetic algorithm parameters for paper strategies** (Now, KRAKEN, code): substantial paper-only backtest improvement
- **Add fixed-point arithmetic primitives to Skynet for numerics rigor** (Now, ENGRES, code): language capability for engineering apps, exercises numerics
- **Prototype simulation stepper in SEAL exercising time-stepped physics** (Now, ENGRES, code): engineering application naming linalg and stepping features
- **Draft spec for dimensional units in AI lang contracts** (Next, ENGRES, doc): research doc for units/dimensional analysis
- **Implement basic matrix operations test harness in Recon for linalg** (Next, LANG, test): supports future ENGRES apps
- **Add testnet ERC-721 template generator stub in AI lang** (Later, SC, smart-contract): testnet only, follows existing ERC-20 work

### 2026-W49
- **Add MACD and Stochastic oscillator to paper krakenbot indicator library** (Now, KRAKEN, code): Paper-only extension of existing indicator work; no live data or orders.
- **Implement volatility-targeted position sizing module for paper-evolve** (Now, KRAKEN, code): Paper-only risk module using historical volatility; stays inside evolve harness.
- **Paper study of BTC/ETH cross-asset correlation decay over 2025-2026** (Now, KRAKEN, doc): Historical analysis report using only archived test data; no trading.
- **Extend paper-evolve fitness with maximum drawdown penalty term** (Now, KRAKEN, code): Multi-objective weighting addition to existing fitness; paper backtests only.
- **Generate equity-curve and trade-distribution PDF reports from paper backtests** (Now, KRAKEN, toolchain): Offline report generator; no network or live execution.
- **Design units and dimensional-analysis stdlib module for Skynet numerics** (Now, ENGRES, doc): Specifies API and error rules; exercises planned numeric rigor feature.
- **Implement basic matrix multiplication with shape checks in SEAL** (Now, ENGRES, code): Written in SEAL; names linalg capability exercised and files gap report.
- **Draft simulation-stepper interface contract for CIOS engineering apps** (Next, ENGRES, doc): Defines stepping API used by future physics/EDA simulators in CIOS languages.
- **Add simple HDL gate-level netlist emitter stub to AI lang** (Next, ENGRES, code): Exercises HDL feature; produces testnet-verifiable output only.
- **Write unit-test harness for Skynet kernel syscall stubs** (Now, M0, test): Host-runnable tests matching existing kernel style; no hardware.
- **Document testnet ERC-20 deployment checklist for AI-lang contracts** (Now, SC, doc): Paper/testnet safe checklist referencing existing template work.

### 2026-W49
- **Add MACD crossover detection module to paper krakenbot indicator library** (Now, KRAKEN, code): Paper-only extension of evolve pipeline; no live data or orders.
- **Paper study of overnight gap statistics on BTC/USDT 2024-2026** (Now, KRAKEN, doc): Historical analysis only; outputs to local report file.
- **Extend paper-evolve fitness with Calmar ratio metric** (Now, KRAKEN, code): Adds drawdown-aware scoring to existing fitness code.
- **Historical volume-profile pattern analysis for krakenbot strategies** (Now, KRAKEN, doc): Paper-only study using archived test data.
- **Add pairwise correlation matrix computation to paper strategy reports** (Now, KRAKEN, code): Offline computation only; integrates with existing reporter.
- **Prototype linear-algebra primitives in Skynet for engineering simulation** (Now, ENGRES, code): Exercises matrix ops and numerics; names required language features.
- **Write specification for units and dimensional analysis in SEAL stdlib** (Now, ENGRES, doc): Research doc listing required operators and error cases.
- **Implement basic fixed-step simulation engine in AI lang** (Next, ENGRES, code): Written in AI lang; exercises numerics and stepping; files gap report.
- **Extend Skynet kernel with syscall table stub for M0** (Next, M0, code): Matches existing boot code style; host-testable unit.
- **Draft HDL feature requirements list for future CIOS EDA tooling** (Later, ENGRES, doc): Pure research notes naming missing language capabilities.

### 2026-W49
- **Implement multi-timeframe aggregation module for paper-evolve backtests** (Now, KRAKEN, code): Paper-only walk-forward compatible module exercising existing fitness hooks.
- **Paper study of maximum drawdown clustering on BTC/USDT 2025-2026 data** (Now, KRAKEN, doc): Historical analysis report only; stays within paper krakenbot scope.
- **Unit tests for paper position sizing under volatility-adjusted risk** (Now, KRAKEN, test): Extends existing paper risk tests; host unit tests only.
- **Implement basic matrix multiplication with units checking in Skynet stdlib** (Now, ENGRES, code): Numerics capability exercise; paper engineering app written in Skynet.
- **Build dimensional-analysis calculator in SEAL for physics simulation stepping** (Now, ENGRES, code): Engineering application naming linalg and units features exercised.
- **Add simple HDL gate-level simulator stub to Skynet language source** (Now, ENGRES, code): Hardware interfacing capability; written in Skynet, paper EDA tool.
- **Write gap report template for engineering apps missing simulation primitives** (Now, ENGRES, doc): Closes gap reports from CIOS-language engineering applications.
- **Implement basic VFS inode stub in Skynet kernel for M4 milestone** (Later, M4, code): OS milestone work after M0-M3; host-testable unit only.

### 2026-W49
- **Add MACD crossover detector to paper-evolve fitness** (Now, KRAKEN, code): Paper-only extension to existing evolve pipeline; no live data or orders.
- **Paper study of weekend gap statistics on BTC/USDT 2024-2026** (Now, KRAKEN, doc): Historical analysis only; stays within paper krakenbot research.
- **Implement volatility-adjusted position sizing module for paper krakenbot** (Now, KRAKEN, code): Simulator extension; paper/testnet safe, no real execution.
- **Extend paper-evolve fitness with maximum adverse excursion penalty** (Now, KRAKEN, code): Adds drawdown-aware term to existing fitness evaluation.
- **History study of volume profile clustering during low-liquidity hours** (Now, KRAKEN, doc): Paper-only dataset analysis for strategy research.
- **Add stochastic oscillator indicator library entry for paper pipeline** (Now, KRAKEN, code): Purely additive to krakenbot indicator set; paper backtests only.
- **Implement dimensionally-aware numeric primitives in Skynet** (Now, ENGRES, code): Core language capability for physics/engineering simulation apps.
- **Build resistor-network calculator exercising units and linalg in AI lang** (Now, ENGRES, code): Engineering application written in CIOS language; names required features.
- **Draft HDL gate-level subset specification for future AI-lang EDA tooling** (Next, ENGRES, doc): Research slice naming missing language features for hardware simulation.
- **Write SEAL stdlib module for basic linear-algebra primitives** (Next, LANG, code): Supports upcoming ENGRES engineering apps; paper-safe.
- **Document numerics rigor requirements for CIOS engineering research kit** (Now, ENGRES, doc): Gap-closure research note; no code changes.

### 2026-W49
- **Implement maximum drawdown and Calmar ratio in paper-evolve fitness** (Now, KRAKEN, code): Extends fitness evaluation for paper strategies only.
- **Paper study of cross-asset correlation decay on 2026-Q4 BTC/ETH data** (Now, KRAKEN, doc): Historical analysis report using offline datasets.
- **Add volatility-targeted position sizing simulator to paper krakenbot** (Now, KRAKEN, code): Pure simulation module for backtests; no execution.
- **Build units/dimensional analysis module in SEAL stdlib** (Now, ENGRES, code): Numerics rigor feature exercised by a units-aware calculator app.
- **Implement basic matrix linalg primitives in Skynet for simulation stepping** (Now, ENGRES, code): Linear algebra capability named by a physics stepper application.
- **Draft HDL gate-level netlist emitter for AI lang testnet contracts** (Next, ENGRES, code): EDA feature exercised by a simple circuit simulator written in AI lang.
- **Add dataset versioning stub and experiment logger to Recon** (Now, ENGRES, code): Research tooling exercised by a STEM experiment harness in SEAL.
- **Write test vectors for Skynet kernel syscall stubs** (Now, M0, test_vectors): Host-unit tests only; matches existing style.
- **Document AI lang numeric type coercion rules for engineering apps** (Now, LANG, doc): Supports numerics rigor roadmap items.
- **Propose minimal package format spec for SEAL hosted modules** (Later, LANG, doc): Research slice for future package manager work.

### 2026-W49
- **Add correlation matrix computation to paper-evolve fitness** (Now, KRAKEN, code): Paper-only extension to existing evolve pipeline; no live data or orders.
- **Implement maximum drawdown simulator for paper krakenbot risk reports** (Now, KRAKEN, code): Paper-only module matching existing risk style; testnet safe.
- **Add covariance-based position sizing to paper strategy library** (Now, KRAKEN, code): Pure paper evolve improvement; chained after existing risk module.
- **Build walk-forward regime filter using realized variance for paper evolve** (Now, KRAKEN, test): Extends current walk-forward harness; paper-only validation.
- **Implement static dimensional analysis types in Skynet numerics stdlib** (Now, ENGRES, code): Language capability for engineering simulators; names units feature exercised.
- **Draft linalg matrix primitives spec for SEAL engineering apps** (Now, ENGRES, doc): Supports future simulation stepping; paper research only.
- **Add basic physics simulation stepper skeleton in AI lang** (Next, ENGRES, code): Exercises numerics and stepping; writes gap report for missing ops.
- **Write unit-test harness for testnet ERC-20 verification vectors** (Now, SC, test): Local VM only; matches existing SC test style.
- **Document Skynet kernel syscall interface for HDL-style hardware stubs** (Later, LANG, doc): Research doc for future EDA tooling; no deployment.

### 2026-W49
- **Add MACD histogram divergence detector to paper-evolve fitness** (Now, KRAKEN, code): Paper-only indicator extension; no live data or orders.
- **Paper study of volume profile clusters on BTC/USDT 2026-Q4** (Now, KRAKEN, doc): Historical analysis only; stays inside test dataset.
- **Implement Kelly-criterion position sizing stub for paper krakenbot** (Now, KRAKEN, code): Paper risk module; no real capital or execution.
- **Extend walk-forward runner with multi-timeframe regime filter** (Now, KRAKEN, test): Paper-only backtest enhancement.
- **History study of correlation decay between ETH and BTC in evolve logs** (Now, KRAKEN, doc): Uses existing paper journal files only.
- **Implement basic matrix multiply with dimensional units in Skynet** (Now, ENGRES, code): Exercises numerics and units; paper simulation only.
- **Write units-aware resistor network calculator in SEAL** (Now, ENGRES, code): Engineering app naming required language features.
- **Draft HDL gate-level netlist emitter spec for AI lang** (Next, ENGRES, doc): Research slice for future EDA tooling.
- **Add simulation-step harness test vectors for linalg primitives** (Now, ENGRES, test): Closes gap report for engineering apps.
- **Toolchain job – install gfortran via cios-toolchain for numerics tests** (Now, TOOLCHAIN, toolchain): Allowlist install only; under disk budget.

### 2026-W49
- **Implement volatility-adjusted position sizing in paper evolve** (Now, KRAKEN, code): Paper-only risk module update using historical volatility, no live orders.
- **Paper history study of 2025-2026 BTC drawdown clusters** (Now, KRAKEN, doc): Analysis of public data for paper strategy research only.
- **Extend paper evolve fitness with max drawdown penalty term** (Now, KRAKEN, code): Multi-objective weighting addition for paper backtests.
- **Paper backtest equity curve and statistics report generator** (Now, KRAKEN, code): Offline PDF/CSV output for walk-forward results only.
- **Implement matrix primitives in Skynet exercising linalg** (Now, ENGRES, code): Numerics and linear algebra capability for future simulators.
- **Draft units and dimensional analysis spec for SEAL** (Now, ENGRES, doc): Language feature design for engineering apps, paper only.
- **Build basic simulation stepper in AI lang for physics** (Next, ENGRES, code): Exercises numerics and stepping; names required language features.
- **Extend M0 kernel unit tests with memory map coverage** (Now, M0, test): Host-testable additions matching existing style.

### 2026-W49
- **Add MACD histogram divergence filter to paper-evolve** (Now, KRAKEN, code): Paper-only indicator addition for krakenbot fitness; no live data or orders.
- **Implement Kelly-criterion position sizing stub for paper risk module** (Now, KRAKEN, code): Paper-only backtest helper; matches existing krakenbot risk style.
- **Paper study of 2026-Q2 BTC flash-crash clustering patterns** (Now, KRAKEN, doc): Historical analysis report using only archived testnet-style data.
- **Add pairwise correlation matrix to paper krakenbot reports** (Now, KRAKEN, code): Extends existing fitness evaluation; paper-only.
- **Walk-forward multi-objective Pareto front generator for paper strategies** (Now, KRAKEN, test): New test harness layer on top of existing walk-forward runner; paper only.
- **Define dimensional-analysis type system for Skynet numerics** (Now, ENGRES, doc): Specifies units rigor needed by future engineering apps.
- **Implement basic matrix multiply and inverse in SEAL stdlib** (Now, ENGRES, code): Exercises linalg capability; written in SEAL, names feature exercised.
- **Write simple Euler integration stepper example in AI lang** (Now, ENGRES, code): Simulation stepping demo; names numerics and stepping features used.
- **Draft gap-report template for engineering apps targeting CIOS languages** (Now, ENGRES, doc): Standard template to be used by all future ENGRES applications.
- **Add testnet-only ERC-20 mint/burn harness skeleton in AI lang** (Next, SC, smart-contract): Local VM test only; follows existing SC template style.

### 2026-W49
- **Add Pearson correlation matrix to paper-evolve fitness** (Now, KRAKEN, code): Paper-only extension to existing evolve fitness; no live data or orders.
- **Implement volatility-targeting wrapper for paper position sizing** (Now, KRAKEN, code): Pure simulation module for krakenbot risk; testnet/paper safe.
- **History study of 2024-2026 BTC regime shifts for paper strategies** (Now, KRAKEN, doc): Offline analysis of public historical series only.
- **Extend paper fitness with maximum drawdown penalty term** (Now, KRAKEN, code): Adds scalar penalty inside existing evolve loop; no external calls.
- **Multi-timeframe EMA crossover backtest harness for paper krakenbot** (Now, KRAKEN, test): Walk-forward style test on local CSV data; fully offline.
- **Implement fixed-point numerics primitives in Skynet for simulation** (Now, ENGRES, code): Adds deterministic decimal arithmetic exercising new language feature.
- **Write units-aware distance calculator in SEAL exercising dimensional types** (Now, ENGRES, code): Sample engineering app naming the units feature it requires.
- **Draft linalg matrix multiply stub spec for Skynet engineering apps** (Now, ENGRES, doc): Research note listing required ops and gap report format.
- **Add simulation timestep harness test vectors for AI lang** (Next, ENGRES, test): Local VM tests only; exercises stepping capability.
- **Implement basic 2D vector simulator in Skynet naming linalg feature** (Now, ENGRES, code): Engineering application that files gap report for missing matrix ops.

### 2026-W49
- **Implement volatility-adjusted position sizing module for paper evolve** (Now, KRAKEN, code): Paper-only risk component using historical std-dev, no live orders.
- **Paper history study of BTC/ETH correlation patterns 2025-2026** (Now, KRAKEN, doc): Offline analysis report only, feeds future fitness weights.
- **Add multi-timeframe EMA filter to paper krakenbot strategy runner** (Now, KRAKEN, code): Paper-only backtest enhancement, chained after existing walk-forward.
- **Implement basic matrix multiply primitive in Skynet for linalg support** (Now, ENGRES, code): Exercises numerics capability; paper-only test vectors.
- **Draft dimensional analysis type spec for SEAL numerics** (Now, ENGRES, doc): Language feature design doc naming units rigor requirement.
- **Add simulation stepping harness stub in AI lang for engineering apps** (Next, ENGRES, code): Paper-only stepper exercising loop and state primitives.
- **Write host-testable unit for Skynet kernel ELF loader edge cases** (Now, M0, test): Matches existing M0 test style, no hardware changes.
- **Add testnet-only ERC-20 balance query helper in AI lang** (Now, SC, smart-contract): Local VM verification only, extends existing template work.

### 2026-W49
- **Add Stochastic oscillator to paper krakenbot indicator library** (Now, KRAKEN, code): Paper-only addition to existing indicator set for evolve fitness.
- **Implement RSI divergence detector in paper-evolve backtest loop** (Now, KRAKEN, code): Paper-only extension of walk-forward validation for strategy candidates.
- **Add volume-weighted average price simulator to paper krakenbot engine** (Now, KRAKEN, code): Paper-only module for position sizing experiments under risk limits.
- **Paper study of 2025 BTC correlation with equity indices** (Now, KRAKEN, doc): Historical analysis report using only archived test data.
- **Add Ichimoku cloud filter to paper strategy regime detection** (Now, KRAKEN, code): Paper-only enhancement to existing EMA/ADX pipeline.
- **Write unit tests for paper krakenbot order book replay accuracy** (Now, KRAKEN, test): Host-only tests matching current paper engine style.
- **Implement Fibonacci extension levels in paper backtest reports** (Now, KRAKEN, code): Paper-only visualization helper for walk-forward outputs.
- **Add correlation matrix computation to paper-evolve risk module** (Now, KRAKEN, code): Paper-only metric for multi-asset candidate evaluation.
- **Paper history study of 2026-Q2 flash crash patterns on Kraken pairs** (Now, KRAKEN, doc): Analysis report using only public archived tick data.
- **Integrate On-Balance Volume into paper krakenbot indicator suite** (Now, KRAKEN, code): Paper-only addition for evolve fitness functions.
- **Build Monte-Carlo noise injection harness for paper strategy robustness** (Now, KRAKEN, test): Paper-only test runner for existing backtest outputs.
- **Add Parabolic SAR trailing logic simulator to paper engine** (Now, KRAKEN, code): Paper-only extension of ATR stop module.
- **Generate paper-only equity curve comparison report across 50 candidates** (Now, KRAKEN, doc): Automated summary using archived testnet-style data.
- **Implement vectorized linear algebra primitives in Skynet for simulation stepping** (Now, ENGRES, code): Core numerics feature exercised by future physics simulators in Skynet.
- **Add dimensional units checker to SEAL stdlib (part A: basic scalar types)** (Now, ENGRES, code): Language capability for engineering apps; paper only.
- **Write sample rigid-body dynamics simulator in Skynet exercising new linalg** (Now, ENGRES, code): Engineering application naming linalg and stepping features used.
- **Draft spec for HDL gate primitives in AI lang (part A: combinational logic)** (Next, ENGRES, doc): Research doc for future EDA tooling in CIOS languages.
- **Add matrix solver test harness for SEAL numerics module** (Now, ENGRES, test): Validates linear algebra used by engineering simulation apps.
- **Implement basic VFS inode cache in Skynet kernel (M4 follow-on)** (Next, M4, code): OS milestone work after M0-M3 items complete.
- **Write test vectors for AI lang type checker on contract templates** (Now, SC, test): Testnet-only verification for existing ERC-20 style templates.
- **Add package formatter rule set for Recon language source** (Later, LANG, toolchain): Tooling improvement for language development workflow.
- **Document gap report template for engineering apps in CIOS languages** (Now, ENGRES, doc): Standardizes closure of missing feature reports from simulators.
- **Add units-aware quantity type example to SEAL tutorial** (Now, ENGRES, doc): Demonstrates dimensional analysis for STEM research kit.
- **Implement simple circuit simulator stub in AI lang exercising HDL features** (Later, ENGRES, code): Engineering application naming new HDL primitives.
- **Add host unit test for SEAL logging hook against journal stub** (Now, LANG, test): Matches existing integration test style for language runtime.
- **Draft experiment dataset loader API for CIOS research tooling** (Next, ENGRES, doc): Specification for dataset tooling used by engineering apps.

### 2026-W49
- **Add MACD histogram and signal line to paper krakenbot indicator library** (Now, KRAKEN, code): paper-only extension of existing indicator set for evolve fitness
- **Implement multi-timeframe RSI divergence detector for paper strategy backtests** (Now, KRAKEN, code): paper-only walk-forward safe module
- **Extend paper krakenbot risk module with Kelly criterion position sizing variant** (Now, KRAKEN, code): paper-only simulation under fixed capital constraints
- **Paper study of 2025 BTC drawdown clustering patterns for krakenbot fitness** (Now, KRAKEN, doc): historical analysis only, no live data feeds
- **Add stochastic oscillator crossover filter to paper evolve candidate evaluation** (Now, KRAKEN, code): paper-only addition to existing indicator pipeline
- **Build paper krakenbot equity curve Monte-Carlo simulator for strategy robustness** (Now, KRAKEN, code): testnet/paper data only, no real orders
- **Implement volume-weighted average price (VWAP) deviation metric for paper reports** (Now, KRAKEN, code): paper-only metric addition
- **Add correlation matrix computation between paper strategy returns and BTC** (Now, KRAKEN, code): walk-forward safe, paper data only
- **Paper krakenbot: history study of 2026-Q2 funding rate effects on long/short bias** (Now, KRAKEN, doc): archival analysis only
- **Implement Ichimoku cloud filter module for paper krakenbot strategy screening** (Now, KRAKEN, code): paper-only backtest component
- **Add Calmar ratio to paper krakenbot performance report generator** (Now, KRAKEN, code): paper-only metric
- **Paper krakenbot: unit tests for custom volatility targeting position sizer** (Now, KRAKEN, test): host-unit tests on simulated returns
- **Build paper-only regime switch backtest harness using hidden Markov model stub** (Now, KRAKEN, code): synthetic and historical paper data only
- **Skynet: implement fixed-point numerics module with unit annotations (ENGRES)** (Now, ENGRES, code): exercises dimensional analysis feature for future simulators
- **SEAL: add basic linear algebra vector/matrix types and dot-product op (ENGRES)** (Now, ENGRES, code): language capability for engineering simulation apps
- **Write sample 1D heat diffusion stepper in Skynet exercising new numerics (ENGRES)** (Now, ENGRES, code): names numerics and stepping features exercised
- **AI lang: add simple HDL gate primitive generator for testnet EDA experiments** (Next, ENGRES, code): language feature for hardware description tooling
- **Draft spec for dimensional units checker in SEAL stdlib (ENGRES)** (Now, ENGRES, doc): research doc naming required language capability
- **Skynet: add simulation timestep scheduler stub for physics-style loops (ENGRES)** (Next, ENGRES, code): unblocks future engineering simulators
- **Implement basic matrix inverter test harness in SEAL for linalg apps (ENGRES)** (Later, ENGRES, test): exercises linalg feature gap report
- **Skynet M0: extend existing kernel test with additional syscall coverage** (Now, M0, test): host-test only, follows current M0 order
- **SEAL: add minimal package manifest parser for hosted stdlib** (Next, LANG, code): follows existing package manager milestone
- **AI lang: write test vectors for closed-loop compiler pass on vesting template** (Now, SC, test_vectors): testnet-only, matches prior SC test job style
- **Document Skynet kernel boot sequence for M0 milestone report** (Now, M0, doc): paper research doc
- **Recon: add simple static analysis pass for language folder hygiene** (Later, LANG, toolchain): local only, no network
- **Write gap report template for engineering apps targeting CIOS languages** (Now, ENGRES, doc): follows engineering research strategy
- **Skynet: host-unit test for proposed memory map extensions (M1 prep)** (Next, M1, test): follows M0 completion order

### 2026-W49
- **Implement stochastic oscillator backtest variant for paper strategies** (Now, KRAKEN, code): Adds walk-forward compatible oscillator to paper krakenbot engine.
- **Paper study of BTC/USDT volume profile clustering 2025-2026** (Now, KRAKEN, doc): Historical analysis report for paper risk module inputs only.
- **Extend paper evolve with maximum drawdown penalty term** (Now, KRAKEN, code): Fitness function update for multi-objective paper backtests.
- **Add RSI divergence detector to paper krakenbot strategy filters** (Now, KRAKEN, code): Paper-only indicator extension for regime-aware evolve.
- **Write host test for paper position sizing Monte-Carlo scenarios** (Now, KRAKEN, test): Validates risk limits under simulated volatility paths.
- **Implement Fibonacci retracement levels in paper indicator suite** (Now, KRAKEN, code): Adds level-based signals to existing paper backtest harness.
- **Paper history study of ETH/BTC correlation during 2026-Q2 events** (Now, KRAKEN, doc): Generates report for future paper strategy weighting.
- **Add Calmar ratio to paper Krakenbot performance metrics** (Now, KRAKEN, code): Extends existing Sharpe/Sortino paper evaluation.
- **Implement Ichimoku cloud filter for paper evolve candidate pruning** (Now, KRAKEN, code): New regime filter integrated into walk-forward paper pipeline.
- **Paper backtest of volatility breakout strategy using ATR bands** (Now, KRAKEN, test): Standalone test harness for existing paper risk module.
- **Generate 2026-Q4 implied volatility surface study (paper data)** (Now, KRAKEN, doc): Report only, no live data feeds or trading.
- **Add session-based time filter to paper krakenbot execution simulator** (Now, KRAKEN, code): Improves paper walk-forward accuracy for intraday patterns.
- **Multi-objective fitness Pareto front visualizer for paper evolve** (Now, KRAKEN, toolchain): Generates plots from paper backtest logs only.
- **Implement linear algebra matrix ops in Skynet stdlib (ENGRES)** (Now, ENGRES, code): Exercises numerics rigor for future simulation apps in Skynet.
- **Draft units/dimensional analysis spec for SEAL numeric types** (Now, ENGRES, doc): Paper design for engineering calculator language feature.
- **Build simple physics stepper simulator in AI lang (ENGRES)** (Now, ENGRES, code): Uses linalg and simulation stepping; names exercised features.
- **Add HDL gate-level primitives stub to Skynet kernel (ENGRES)** (Next, ENGRES, code): EDA tooling foundation written in Skynet, testnet safe.
- **Write dataset loader helper for SEAL experiment tooling (ENGRES)** (Now, ENGRES, toolchain): Supports STEM research kit apps in SEAL.
- **Implement basic matrix solver test in Skynet for linalg gap report** (Next, ENGRES, test): Closes gap from prior engineering app; Skynet only.
- **Add testnet ERC-20 mint/burn harness in AI lang** (Now, SC, smart-contract): Local VM only, extends existing testnet template.
- **Document Skynet syscall interface for M3 ABI milestone** (Now, M3, doc): Completes header-level spec for existing kernel work.
- **Implement host-testable ELF section walker in Skynet M5** (Next, M5, code): Follows prior M5 stack layout tests.
- **Add Recon language formatter skeleton (paper only)** (Later, LANG, toolchain): Standalone tool, no network or live components.
- **Write SEAL package manager design for LANG milestone** (Next, LANG, doc): Research doc only, follows existing package manager stub.
- **Add basic VFS inode stub to Skynet M4 work** (Later, M4, code): Paper design and host test, follows FAT chain work.
- **Create engineering research gap report template for CIOS apps** (Now, ENGRES, doc): Standardizes closure of feature gaps from ENGRES jobs.

### 2026-W49
- **Implement RSI divergence detector for paper evolve** (Now, KRAKEN, code): paper-only signal filter extension
- **Paper study of BTC/USDT volume profile patterns** (Now, KRAKEN, doc): historical analysis for strategy research
- **Add maximum drawdown metric to paper fitness** (Now, KRAKEN, code): paper-only risk metric addition
- **Implement correlation matrix calculator for multi-asset paper strategies** (Now, KRAKEN, code): paper-only multi-symbol analysis tool
- **Add Kalman filter smoother to paper signal processing** (Now, KRAKEN, code): paper-only filter for evolve candidates
- **History study of 2026-Q4 flash crash events** (Now, KRAKEN, doc): paper-only volatility event report
- **Unit tests for paper position rebalancing logic** (Now, KRAKEN, test): paper-only risk module coverage
- **Extend paper evolve with genetic algorithm parameter tuning** (Now, KRAKEN, code): paper-only optimization extension
- **Add VWAP indicator to Krakenbot paper pipeline** (Now, KRAKEN, code): paper-only execution metric
- **Simulate slippage models in paper backtests** (Now, KRAKEN, code): paper-only execution realism
- **Fitness function ablation study on paper strategies** (Now, KRAKEN, doc): paper-only analysis of weighting effects
- **Implement Ichimoku cloud indicator for paper evolve** (Now, KRAKEN, code): paper-only multi-component indicator
- **Paper report on overnight gap risk in crypto** (Now, KRAKEN, doc): historical gap analysis for risk
- **ENGRES: Implement fixed-point numerics primitives in Skynet** (Now, ENGRES, code): exercises numerics rigor for engineering apps
- **ENGRES: Build matrix multiplication simulator in SEAL** (Now, ENGRES, code): linalg capability exercised by simulation app
- **ENGRES: Add units/dimensional analysis types to AI lang** (Next, ENGRES, code): language feature for engineering calculators
- **ENGRES: Write physics stepping simulator in Skynet** (Now, ENGRES, code): simulation stepping exercised by STEM app
- **Skynet: Add host-testable ELF header validator** (Now, M0, test): extends existing M0 kernel work
- **SEAL: Draft minimal package manifest format spec** (Next, LANG, doc): supports future package manager
- **AI lang: Add testnet ERC-20 deployment stub generator** (Now, SC, smart-contract): testnet-only template extension
- **Recon: Add static analysis pass for syscall stubs** (Later, LANG, toolchain): lab-only static checker
- **Write design doc for HDL gate primitives in CIOS** (Next, ENGRES, doc): EDA feature roadmap for hardware apps
- **Dataset loader stub for experiment tooling in SEAL** (Now, ENGRES, code): research tooling exercised by dataset apps
- **Skynet: Define syscall ABI header for M3** (Next, M3, code): prepares M3 ABI work
- **Add hardware interrupt stub example to Skynet tree** (Later, M10, code): driver interface sketch
- **Test harness for local VM smart-contract execution** (Now, SC, test): testnet VM only
- **ENGRES: Linear solver prototype in AI lang** (Next, ENGRES, code): linalg exercised by solver engineering app

### 2026-W49
- **Paper history study of 2026 BTC-ETH correlation patterns** (Now, KRAKEN, doc): Analysis of public historical data only.
- **Add max drawdown and Calmar ratio to paper fitness evaluation** (Now, KRAKEN, code): Paper-only metrics for strategy evolution.
- **Paper backtest harness for mean-reversion crypto pairs** (Now, KRAKEN, test): Walk-forward on simulated Kraken data only.
- **Enhance paper risk module with Kelly criterion variant** (Now, KRAKEN, code): Paper-only sizing logic, no real orders.
- **Study of simulated slippage effects on paper krakenbot** (Now, KRAKEN, doc): Historical data analysis, testnet safe.
- **Add RSI divergence filter to paper indicator library** (Now, KRAKEN, code): Extension for evolve candidate strategies.
- **Multi-timeframe analysis stub for paper krakenbot** (Now, KRAKEN, code): Paper-only framework, no live execution.
- **Fitness penalty term for excessive trade frequency (paper)** (Now, KRAKEN, code): Multi-objective evolve weighting addition.
- **Historical flash-crash pattern study on public Kraken data** (Now, KRAKEN, doc): Paper research report only.
- **Monte Carlo robustness tester for paper strategies** (Now, KRAKEN, test): Simulated paths, paper-only validation.
- **Add VWAP indicator to paper krakenbot evolve pipeline** (Now, KRAKEN, code): Paper-only technical indicator.
- **Genetic entry/exit rule optimizer for paper krakenbot** (Now, KRAKEN, code): Fitness-driven evolution on historical data.
- **Implement fixed-point numerics with units in Skynet stdlib** (Now, ENGRES, code): Exercises dimensional analysis for engineering apps.
- **Write basic matrix linalg primitives in SEAL (ENGRES)** (Now, ENGRES, code): Linear algebra capability named in simulation app.
- **Draft simulation stepping API spec for CIOS languages** (Now, ENGRES, doc): Supports future HDL/EDA and STEM tooling.
- **Add dataset loader stub to Skynet for experiment tooling** (Now, ENGRES, code): Paper research kit component in Skynet.
- **Implement simple HDL gate primitives in AI lang (testnet)** (Next, ENGRES, code): EDA feature exercised by sample circuit simulator.
- **Write unit test harness for Skynet fixed-point math** (Now, M0, test): Host-testable, matches existing kernel style.
- **Document SEAL journal hook integration with OS scheduler** (Now, LANG, doc): Paper design note, no runtime changes.
- **Add minimal testnet ERC-20 verifier in AI lang** (Next, SC, smart-contract): Local VM only, follows existing SC chain.
- **Propose LSP extension for Skynet syntax in Recon** (Later, LANG, toolchain): Tooling job unblocking M3 ABI work.
- **Extract ELF header validator into host unit test** (Now, M5, test): Matches prior M5 test patterns, no deletions.
- **Define numerics rigor gap report template for ENGRES apps** (Now, ENGRES, doc): Standardizes closure of engineering feature gaps.
- **Add basic VFS read stub declaration in Skynet headers** (Later, M4, code): Follows M0-M3 order, paper only.
- **Write sample calculator exercising SEAL units module** (Next, ENGRES, code): Engineering application naming units feature.
- **Integrate Recon scanner output into static test sweep** (Next, LANG, test): Extends existing sweep script safely.

### 2026-W49
- **Implement stochastic oscillator %K/%D for paper-evolve fitness** (Now, KRAKEN, code): paper-only, integrates with existing walk-forward runner
- **Paper study of 2025 BTC drawdown clustering patterns** (Now, KRAKEN, doc): historical analysis only, no trading
- **Extend paper position sizing with Kelly fraction variant** (Now, KRAKEN, code): simulation-only risk module addition
- **Add RSI divergence detector to paper evolve strategy filters** (Now, KRAKEN, code): paper-only indicator for candidate pruning
- **Write unit tests for paper Krakenbot volatility targeting** (Now, KRAKEN, test): host tests on simulated returns only
- **Implement Ichimoku cloud components for paper backtest reports** (Now, KRAKEN, code): paper-only, chained after existing indicator work
- **Paper study of ETH/BTC correlation decay over 2024-2026** (Now, KRAKEN, doc): offline dataset analysis
- **Add multi-timeframe EMA alignment filter to paper evolve** (Now, KRAKEN, code): simulation-only strategy enhancement
- **Generate paper-only equity curve Monte-Carlo report generator** (Now, KRAKEN, toolchain): uses existing backtest outputs, no live execution
- **Implement volume-weighted average price (VWAP) deviation metric** (Now, KRAKEN, code): paper Krakenbot fitness addition
- **Write test harness for paper risk parity allocation** (Now, KRAKEN, test): simulated portfolio tests only
- **Paper study of overnight gap statistics on major pairs** (Now, KRAKEN, doc): historical data slice analysis
- **Add commodity channel index (CCI) to paper indicator suite** (Now, KRAKEN, code): paper-only extension
- **Implement fixed-point decimal arithmetic module in Skynet** (Now, ENGRES, code): numerics capability for engineering apps, paper only
- **Write dimensional-analysis type checker stub for SEAL** (Now, ENGRES, code): units feature exercised by future simulator
- **Draft linear-algebra matrix ops spec for AI lang stdlib** (Now, ENGRES, doc): supports simulation stepping research
- **Build simple ODE stepper example in Skynet for physics sim** (Next, ENGRES, code): names numerics and stepping features exercised
- **Add HDL gate-level netlist emitter to AI lang** (Later, ENGRES, toolchain): EDA capability for hardware research apps
- **Implement basic vector norm and dot-product in SEAL** (Now, ENGRES, code): linalg primitive for engineering calculators
- **Document Skynet kernel syscall table for M3** (Next, M3, doc): follows existing M0/M1 work
- **Add minimal VFS inode cache stub in Skynet** (Later, M4, code): after M3 ABI completion
- **Specify dataset loader interface for CIOS experiment tooling** (Now, ENGRES, doc): research kit primitive
- **Implement simulation clock and event queue in SEAL** (Next, ENGRES, code): stepping feature exercised by future apps
- **Write host test for Skynet ELF loader edge cases** (Now, M5, test): matches existing M5 test style
- **Draft engineering app gap report template for Drive** (Now, ENGRES, doc): per strategy doc
- **Add basic matrix multiply kernel to AI lang numeric lib** (Later, ENGRES, code): linalg for STEM research kit

### 2026-W49
- **Implement paper-only Kelly criterion position sizing variant for krakenbot** (Now, KRAKEN, code): Backtest-safe risk module addition using historical volatility only.
- **Run walk-forward study of 2026-Q2 BTC mean-reversion on paper krakenbot** (Now, KRAKEN, test): Generates report from cached data; no live execution.
- **Add maximum drawdown and Calmar ratio to paper evolve fitness metrics** (Now, KRAKEN, code): Extends existing Sharpe/Sortino calculations in paper mode.
- **Paper study of overnight gap statistics on Kraken historical feeds** (Now, KRAKEN, doc): Analysis report only; uses existing dataset snapshots.
- **Implement correlation filter between BTC and ETH for paper strategy selection** (Now, KRAKEN, code): Added to evolve pipeline; paper backtests only.
- **Extend paper krakenbot with session-based volume profile indicator** (Now, KRAKEN, code): New indicator exercising Skynet numerics; paper-only.
- **Write unit tests for paper-only multi-timeframe signal aggregation** (Now, KRAKEN, test): Tests existing krakenbot modules without network calls.
- **Add Pareto-front multi-objective reporting to paper evolve runs** (Now, KRAKEN, code): Improves fitness output for paper candidate ranking.
- **Historical study of funding-rate impact on paper perpetual strategies** (Now, KRAKEN, doc): Report generated from public archived data only.
- **Implement RSI divergence detector for paper krakenbot evolve** (Now, KRAKEN, code): Paper-only addition to indicator and fitness modules.
- **Backtest harness for paper krakenbot under varying slippage models** (Now, KRAKEN, test): Simulates execution friction on cached tick data.
- **Add Hurst exponent filter to paper strategy regime detection** (Now, KRAKEN, code): Extends existing ADX/EMA filter in evolve pipeline.
- **Generate paper krakenbot equity curve comparison report across 2025-2026** (Now, KRAKEN, doc): Uses existing backtest artifacts; no new data fetches.
- **Implement linear-algebra matrix primitives in Skynet for simulation kernels** (Now, ENGRES, code): Exercises numerics capability; paper engineering simulator only.
- **Write dimensional-analysis unit checker prototype in SEAL stdlib** (Now, ENGRES, code): Targets engineering apps; reports gaps for future language work.
- **Draft spec for fixed-point numeric types in AI lang for EDA tooling** (Now, ENGRES, doc): Research doc naming required language features for simulators.
- **Build simple physics stepper example in Skynet exercising linalg** (Now, ENGRES, code): Engineering application that files gap report on missing ops.
- **Add test harness for Skynet kernel syscall stubs on host** (Now, M0, test): Matches existing host-test style; no hardware changes.
- **Document SEAL logging contract with journal hook for engineering apps** (Now, LANG, doc): Supports future STEM research kit usage.
- **Implement basic VFS read stub in Skynet for M4 milestone** (Next, M4, code): Paper/testnet safe; follows M0-M3 order.
- **Add local-VM testnet deployment helper for AI-lang ERC20 template** (Next, SC, toolchain): Uses only allowed cios-toolchain; testnet verification.
- **Write design note on HDL gate primitives for future EDA in CIOS** (Next, ENGRES, doc): Names required language features; research only.
- **Extend Recon scanner with static analysis pass for Skynet sources** (Later, LANG, toolchain): Lab-environment only; no network deployment.
- **Prototype simulation timestep controller in SEAL for engineering research** (Now, ENGRES, code): Application exercising units and stepping; files gap report.
- **Add host-testable ELF header validator to Skynet boot path** (Now, M0, test): Completes existing M5 test coverage without new deps.
- **Implement dataset loader stub for experiment tooling in Skynet** (Next, ENGRES, code): Supports STEM research kit; names missing linalg features.

### 2026-W49
- **Add RSI divergence detector to paper krakenbot evolve** (Now, KRAKEN, code): paper-only indicator extension for fitness
- **Implement volume-weighted average price (VWAP) in paper strategy library** (Now, KRAKEN, code): paper-only indicator for krakenbot backtests
- **Extend paper-evolve with correlation matrix fitness term** (Now, KRAKEN, code): multi-asset paper risk metric addition
- **Paper study of 2026-Q4 BTC drawdown clusters** (Now, KRAKEN, doc): historical volatility research, paper only
- **Add maximum drawdown constraint to paper position sizing tests** (Now, KRAKEN, test): risk module extension for walk-forward
- **Implement Kalman filter smoother for paper krakenbot signals** (Now, KRAKEN, code): advanced indicator for evolve pipeline, paper only
- **Generate paper backtest equity curve comparison report** (Now, KRAKEN, doc): summary of existing strategy variants
- **Add session-based time filter to paper krakenbot engine** (Now, KRAKEN, code): intraday risk control for backtests
- **Paper study of funding rate impact on strategy fitness** (Now, KRAKEN, doc): historical kraken data analysis only
- **Implement Pareto front archive in paper multi-objective evolve** (Now, KRAKEN, code): fitness improvement for candidate selection
- **Add stochastic oscillator to paper indicator suite** (Now, KRAKEN, code): extends existing library for backtests
- **Walk-forward optimization of paper strategy hyperparameters** (Now, KRAKEN, test): chained extension of existing harness
- **Paper history study of ETH/BTC ratio mean reversion** (Now, KRAKEN, doc): volatility clustering research only
- **Add Kelly criterion variant to paper risk sizing module** (Now, KRAKEN, code): fitness and sizing experiment, paper only
- **Implement dimensional units checker in Skynet numerics stdlib** (Now, ENGRES, code): language capability for engineering apps, exercises units
- **Build 2D rigid-body simulator in SEAL exercising linalg primitives** (Now, ENGRES, code): application naming linalg and stepping features exercised
- **Add fixed-point matrix multiply to Skynet for simulation stepping** (Now, ENGRES, code): numerics rigor capability, paper safe
- **Draft HDL gate-level netlist emitter for AI lang** (Next, ENGRES, code): EDA feature for hardware interfacing roadmap
- **Write dataset loader and experiment harness in SEAL** (Now, ENGRES, toolchain): research tooling exercising package and logging
- **Implement basic linear solver stub in Skynet for STEM kit** (Next, ENGRES, code): closes gap for engineering calculator apps
- **Add test vectors for Skynet kernel ELF loader edge cases** (Now, M0, test_vectors): host-testable unit matching existing style
- **Document SEAL stdlib contract for simulation timestep hook** (Now, LANG, doc): interface spec for engineering apps
- **Extend AI lang testnet SC verifier with event log checks** (Next, SC, smart-contract): local VM only, testnet safe
- **Implement basic LSP completion stub for SEAL syntax** (Later, LANG, toolchain): language server feature for hosted lang
- **Write host unit test for Skynet memory map parser variants** (Now, M0, test): matches existing M0 test harness style
- **Add configurable journal hook example to Reptilian kernel stub** (Next, M3, code): syscall interface for OS milestone
- **Draft minimal VFS inode walker spec for M4** (Later, M4, doc): design slice ahead of implementation
- **Propose package manifest format for SEAL hosted modules** (Next, LANG, doc): enables future package manager work

### 2026-W49
- **Add MACD crossover detector to paper krakenbot evolve fitness** (Now, KRAKEN, code): Paper-only indicator addition for strategy evolution.
- **Implement VWAP calculator module for paper krakenbot reports** (Now, KRAKEN, code): Paper-only volume-weighted metric, no live data.
- **Paper study of overnight gap statistics on BTC/USDT test sets** (Now, KRAKEN, doc): Historical analysis using offline datasets only.
- **Add stochastic oscillator to paper indicator library** (Now, KRAKEN, code): Paper-only extension for krakenbot backtests.
- **Extend paper evolve fitness with maximum drawdown penalty term** (Now, KRAKEN, code): Risk adjustment for offline strategy optimization.
- **Historical analysis of flash-crash signatures in paper price feeds** (Now, KRAKEN, doc): Study limited to archived test vectors.
- **Simulate multi-asset paper portfolio rebalancing engine** (Now, KRAKEN, code): Offline position sizing simulator for evolve candidates.
- **Add on-balance volume filter to paper krakenbot pipeline** (Now, KRAKEN, code): Paper-only momentum indicator integration.
- **Implement risk-parity allocation for paper position sizing tests** (Now, KRAKEN, code): Test harness for offline risk models.
- **Paper backtest equity-curve PDF generator** (Now, KRAKEN, toolchain): Offline report tooling using existing test data.
- **Study of mean-reversion versus momentum regime frequency in 2025 paper data** (Now, KRAKEN, doc): Statistical summary of offline historical sets.
- **Implement Ichimoku cloud screening for paper candidate strategies** (Now, KRAKEN, code): Paper-only filter addition to evolve loop.
- **Add genetic parameter tuning helper to paper evolve fitness** (Now, KRAKEN, code): Offline optimization aid for krakenbot.
- **Paper-only pairwise correlation matrix for strategy diversification** (Now, KRAKEN, code): Computation on static test datasets.
- **Implement fixed-point arithmetic primitives in Skynet stdlib** (Now, ENGRES, code): Numerics rigor feature exercised by future engineering apps.
- **Draft dimensional-analysis type spec for SEAL** (Now, ENGRES, doc): Units system design for engineering calculations.
- **Build simple physics simulation stepper example in AI lang** (Next, ENGRES, code): Simulation stepping capability named in app.
- **Add matrix multiplication kernel to Skynet linalg module** (Now, ENGRES, code): Linear algebra primitive for STEM research kit.
- **Write HDL netlist generator stub in AI lang** (Later, ENGRES, toolchain): EDA feature exercised by circuit simulator app.
- **Dataset loader and experiment tracker in SEAL stdlib** (Next, ENGRES, code): Research tooling exercised by engineering apps.
- **Hardware timer interface header for Skynet kernel** (Later, ENGRES, doc): Hardware interfacing spec for future drivers.
- **Host test vectors for floating-point edge cases in Recon** (Now, ENGRES, test): Numerics validation for engineering workloads.
- **Document linear resource types for CIOS contract examples** (Later, FUTURE, doc): Research doc supporting Move-style engineering apps.
- **Simple digital-circuit simulator written in SEAL** (Next, ENGRES, code): HDL/EDA application naming simulation features.
- **Basic linear solver module in Skynet for research kit** (Now, ENGRES, code): Linalg capability exercised by STEM calculator.
- **Statistical analysis example app in AI lang** (Later, ENGRES, code): Dataset tooling exercised by engineering research kit.
- **Draft simulation time-stepping API spec** (Now, ENGRES, doc): Core stepping primitive for simulators.
- **Add netlist parser helper to SEAL stdlib** (Next, ENGRES, toolchain): EDA feature exercised by circuit tools.

### 2026-W49
- **Implement MACD indicator for paper-evolve fitness** (Now, KRAKEN, code): paper-only addition to existing indicator library, no live data
- **Add stochastic oscillator to paper krakenbot engine** (Now, KRAKEN, code): extends paper indicator set for evolve
- **Walk-forward backtest of multi-timeframe EMA crossover** (Now, KRAKEN, test): paper-only harness using existing data slices
- **Extend paper risk module with Kelly fraction sizing** (Now, KRAKEN, code): simulation only, no real capital
- **History study of ETH/BTC correlation decay 2025-2026** (Now, KRAKEN, doc): offline dataset analysis
- **Add volume-weighted average price (VWAP) to paper indicators** (Now, KRAKEN, code): paper-evolve extension
- **Fitness ablation test for transaction-cost penalties** (Now, KRAKEN, test): paper-only backtest sweep
- **Implement parabolic SAR trailing logic in paper simulator** (Now, KRAKEN, code): extends existing ATR stop code
- **Paper report on overnight gap statistics for BTC** (Now, KRAKEN, doc): historical study only
- **Add commodity channel index (CCI) to paper library** (Now, KRAKEN, code): paper-only indicator
- **Multi-objective evolve run with drawdown + return weighting** (Now, KRAKEN, test): remote T4 batch, paper data only
- **Paper study of funding-rate impact on perpetual strategies** (Now, KRAKEN, doc): offline analysis of public history
- **Add on-balance volume (OBV) filter to paper evolve** (Now, KRAKEN, code): extends indicator set safely
- **Implement fixed-point matrix multiply primitive in Skynet** (Now, ENGRES, code): exercises numerics rigor for linalg apps
- **Build 2D physics stepping simulator in SEAL with units** (Now, ENGRES, code): names dimensional-analysis feature exercised
- **Draft spec for dimensional-analysis checker in AI lang** (Now, ENGRES, doc): supports future engineering apps
- **Add basic linear-algebra test vectors for Skynet** (Now, ENGRES, test): paper-only verification of matrix ops
- **Write HDL stub generator example in AI lang** (Next, ENGRES, code): exercises EDA feature for hardware apps
- **Implement simple circuit simulator in SEAL** (Next, ENGRES, code): names simulation-stepping capability
- **Add dataset loader stub to Skynet stdlib** (Now, LANG, toolchain): supports experiment tooling roadmap
- **Extend Skynet kernel with basic syscall table test** (Now, M0, test): continues M0 hardening
- **Draft minimal VFS interface contract for M4** (Next, M4, doc): research doc only
- **Write unit tests for Skynet bytecode loop edge cases** (Now, M0, test): matches existing interpreter style
- **Document SEAL journal hook contract for engineering logs** (Now, LANG, doc): closes gap for simulator apps
- **Add formatter rule set for AI lang numeric literals** (Next, LANG, toolchain): supports numerics rigor
- **Implement basic experiment harness in SEAL** (Later, ENGRES, code): dataset tooling for research kit

### 2026-W49
- **Implement RSI divergence filter for paper evolve fitness** (Now, KRAKEN, code): paper-only backtest-safe addition to strategy evaluation.
- **Paper study of cross-asset correlation decay on 2025-2026 data** (Now, KRAKEN, doc): historical analysis only, no execution.
- **Add maximum drawdown penalty term to paper fitness function** (Now, KRAKEN, code): extends existing multi-objective weighting in paper evolve.
- **Implement Monte Carlo robustness runner for paper strategies** (Now, KRAKEN, test): paper-only simulation harness using existing backtest engine.
- **Add VWAP indicator and paper backtest coverage** (Now, KRAKEN, code): paper-only technical indicator for Krakenbot pipeline.
- **Historical study of slippage distributions in paper order fills** (Now, KRAKEN, doc): analysis of simulated execution impact, testnet safe.
- **Paper implementation of volatility-targeted position sizing** (Now, KRAKEN, code): extends risk module for paper-only strategies.
- **Add multi-timeframe aggregation helper to paper evolve** (Now, KRAKEN, code): paper-only data prep utility for strategy candidates.
- **Paper study of flash-crash pattern frequency on BTC** (Now, KRAKEN, doc): historical volatility clustering report only.
- **Add turnover penalty to multi-objective paper fitness** (Now, KRAKEN, code): paper-only extension of existing fitness weighting.
- **Paper backtest of mean-reversion family strategies** (Now, KRAKEN, test): walk-forward safe tests using existing harness.
- **Implement Kelly-criterion paper sizing calculator** (Now, KRAKEN, code): paper-only risk module addition.
- **Implement fixed-point numerics module in Skynet** (Now, ENGRES, code): exercises numerics rigor capability, paper only.
- **Add dimensional units types to SEAL stdlib** (Next, ENGRES, code): language feature for engineering apps, testnet safe.
- **Write basic linalg matrix ops stub in AI lang** (Now, ENGRES, code): supports simulation stepping, written in CIOS language.
- **Draft HDL gate-level simulation spec for CIOS** (Later, ENGRES, doc): engineering research roadmap item, no hardware.
- **Build simple physics stepper example in Skynet** (Next, ENGRES, code): names simulation and numerics features exercised.
- **Add experiment dataset loader to SEAL** (Now, ENGRES, toolchain): research tooling for gap reports, paper only.
- **Write engineering calculator app in AI lang exercising units** (Next, ENGRES, code): application names required language features.
- **Close units gap report with test vectors in Skynet** (Now, ENGRES, test): follows engineering-research-strategy doc.
- **Add testnet ERC-20 deployment harness unit test** (Now, SC, test): local VM only, extends existing SC chain.
- **Draft minimal LSP extension spec for SEAL** (Now, LANG, doc): language tooling research, paper safe.
- **Add Recon network scanner test vectors** (Later, LANG, test): lab environment only, follows existing Recon work.
- **Write SEAL package manager design slice** (Next, LANG, doc): unblocks later package work, no secrets.
- **Extract boot memory map unit test for host CI** (Now, M0, test): matches existing M0 extraction pattern.

### 2026-W49
- **Add RSI divergence detection module to paper krakenbot indicator library** (Now, KRAKEN, code): Paper-only extension of existing indicator work, no live data.
- **Implement Monte Carlo robustness tester for paper-evolve strategies** (Now, KRAKEN, test): Paper-only simulation harness using historical BTC/USDT slices.
- **Paper study of overnight gap statistics extended to ETH/USDT pairs** (Now, KRAKEN, doc): Historical analysis only, no trading signals generated.
- **Extend paper-evolve fitness with profit-factor and recovery-factor metrics** (Now, KRAKEN, code): Adds two scalar fitness terms to existing multi-objective evaluator.
- **Add session-based volume profile indicator for paper krakenbot** (Now, KRAKEN, code): Paper-only module operating on replayed tick data.
- **History study of correlation breakdown events 2024-2026 for paper risk models** (Now, KRAKEN, doc): Pure research report on past market regimes.
- **Implement walk-forward anchor-date scheduler for paper strategy backtests** (Now, KRAKEN, code): Extends existing walk-forward runner with configurable anchor logic.
- **Add Kelly-criterion position sizing simulator under paper risk limits** (Now, KRAKEN, code): Paper-only calculator using simulated equity curves.
- **Paper study of weekend effect patterns on major crypto pairs** (Now, KRAKEN, doc): Statistical summary of historical returns only.
- **Extend paper-evolve with regime-filtered candidate pruning step** (Now, KRAKEN, code): Adds ADX/EMA filter already prototyped in prior jobs.
- **Build dimensional-analysis matrix library in SEAL exercising unit tracking** (Now, ENGRES, code): Implements checked matrix ops for physics simulation stepping.
- **Write specification for linear-algebra primitives in Skynet numerics stdlib** (Now, ENGRES, doc): Captures requirements from prior ENGRES calculator jobs.
- **Implement basic simulation stepper with unit-checked time integration in SEAL** (Now, ENGRES, code): Exercises numerics and dimensional features for engineering apps.
- **Add HDL gate-level netlist emitter stub to AI-lang for EDA tooling** (Next, ENGRES, toolchain): Paper-only generator targeting testnet verification flows.
- **Draft experiment logging harness spec for CIOS research kit in Skynet** (Now, ENGRES, doc): Defines dataset and run-recording interfaces for STEM apps.
- **Implement shape-checked vector dot-product primitive in SEAL** (Now, ENGRES, code): Small numerics building block named in gap reports.
- **Write test vectors for units-aware scalar arithmetic in Skynet** (Now, ENGRES, test_vectors): Validates dimensional analysis before larger simulation work.
- **Add basic linalg solver skeleton exercising matrix inversion in SEAL** (Next, ENGRES, code): Follow-on to matrix multiplication job, names required features.
- **Document interface between SEAL journal hook and engineering experiment recorder** (Now, LANG, doc): Captures logging contract for research tooling.
- **Add unit-test harness for Skynet syscall memory-map parser** (Now, M0, test): Host-runnable tests matching existing kernel stub style.
- **Draft minimal testnet ERC-20 deployment checklist update for AI-lang** (Now, SC, smart-contract): Extends prior checklist with local VM verification steps.
- **Implement bytecode interpreter loop extension for kernel syscalls in Skynet** (Next, M0, code): Incremental addition to existing interpreter work.
- **Add package manager skeleton for SEAL hosted language** (Next, LANG, toolchain): Follows language roadmap order, no Drive overwrites.
- **Write sample vesting-contract template generator in AI-lang for testnet** (Next, SC, smart-contract): Paper/testnet only, exercises existing Solidity emitter.
- **Extract host-testable boot memory map parser unit from Skynet** (Now, M0, code): Matches style of prior extraction jobs.
- **Add LSP syntax stub for Recon language (paper-only)** (Later, LANG, toolchain): Small server-side stub, no network deployment.
- **Document SEAL vs Skynet logging contract for journal hooks** (Now, LANG, doc): Research doc only, no code changes.
- **Add configurable risk-parity weighting option to paper-evolve fitness** (Now, KRAKEN, code): Paper-only extension of multi-objective evaluator.

### 2026-W49
- **Add MACD histogram divergence detector to paper-evolve indicators** (Now, KRAKEN, code): paper-only extension to existing indicator suite, no live data.
- **Implement multi-timeframe EMA alignment filter for paper strategy backtests** (Now, KRAKEN, code): paper-only, uses existing walk-forward harness.
- **History study of 2026-Q4 BTC funding rate patterns on paper data** (Now, KRAKEN, doc): paper-only analysis of historical volatility and funding.
- **Add maximum adverse excursion metric to paper-evolve fitness reports** (Now, KRAKEN, code): extends existing risk module for paper strategies only.
- **Paper backtest of mean-reversion strategy using Bollinger %B on alt pairs** (Now, KRAKEN, test): paper-only, no live orders or keys.
- **Extend paper position sizing with Kelly criterion variant under drawdown cap** (Now, KRAKEN, code): paper-only simulation, chained after existing risk jobs.
- **Implement linear algebra primitives with dimensional units in Skynet** (Now, ENGRES, code): numerics capability for engineering apps, paper only.
- **Write matrix-based covariance simulator in SEAL exercising new linalg** (Now, ENGRES, code): engineering application naming Skynet units feature.
- **Add simulation stepping API stub with fixed timestep to Skynet stdlib** (Now, ENGRES, code): supports physics/EDA simulators, gap report filed.
- **Draft dataset experiment harness spec for CIOS engineering research** (Now, ENGRES, doc): paper-only tooling doc naming required language features.
- **Implement basic HDL gate primitives in AI lang for testnet EDA toy** (Next, ENGRES, code): hardware interfacing capability, testnet SC only.
- **Add minimal package formatter stub for SEAL hosted compiler** (Next, LANG, toolchain): toolchain job unblocking M3.
- **Draft testnet ERC-721 reference template in AI lang** (Now, SC, smart-contract): testnet verification only, no live deploy.
- **Extract host-testable memory map unit test from Skynet boot code** (Now, M0, test): follows existing boot parser work.
- **Add configurable ADX threshold filter to paper-evolve regime module** (Now, KRAKEN, code): paper-only improvement to existing dual EMA filter.
- **Paper study of 2026 volatility clustering across 5 major pairs** (Now, KRAKEN, doc): historical data study for fitness weighting.
- **Implement stochastic RSI crossover signal in paper indicator library** (Now, KRAKEN, code): extends existing Stochastic and RSI modules.
- **Add Pareto-front multi-objective ranking to paper evolve reports** (Now, KRAKEN, code): fitness extension, chained after weighting job.
- **Write physics rigid-body stepping example in Skynet naming units API** (Next, ENGRES, code): simulation application filing gap on timestep precision.
- **Implement vector norm and dot-product with units in SEAL** (Now, ENGRES, code): linalg capability for engineering apps.
- **Add LSP hover doc generator stub for Skynet kernel types** (Next, LANG, toolchain): language server feature.
- **Write minimal test harness for AI lang vesting contract template** (Next, SC, test): testnet only, follows existing template.
- **Document Skynet journal hook contract for engineering simulators** (Now, LANG, doc): supports ENGRES apps.
- **Add walk-forward window size sweep to paper strategy reports** (Now, KRAKEN, code): paper-only extension to existing harness.
- **History study of paper strategy Sharpe decay over 2026-Q2 data** (Now, KRAKEN, doc): risk metric analysis for fitness.
- **Implement basic linalg solver stub in Skynet for covariance jobs** (Now, ENGRES, code): numerics feature exercised by ENGRES simulator.
- **Add Recon language syntax test vectors for LSP stub** (Later, LANG, test): toolchain support.

### 2026-W49
- **Add MACD histogram and signal line to paper krakenbot indicator suite** (Now, KRAKEN, code): Paper-only extension of existing indicator library for evolve fitness.
- **Implement multi-timeframe correlation filter for paper strategy selection** (Now, KRAKEN, code): Paper-only backtest module using historical BTC/USDT data.
- **Extend paper evolve with Calmar ratio penalty in fitness evaluation** (Now, KRAKEN, code): Paper-only addition to existing risk-adjusted metrics.
- **Paper study of 2025-2026 BTC drawdown clustering patterns** (Now, KRAKEN, doc): Historical analysis report using public test data only.
- **Add volume-weighted average price deviation metric to paper reports** (Now, KRAKEN, code): Paper-only indicator for krakenbot backtest harness.
- **Walk-forward optimization of paper strategy entry thresholds** (Now, KRAKEN, test): Paper-only extension of existing cross-validation runner.
- **Implement RSI divergence detector for paper evolve candidates** (Now, KRAKEN, code): Paper-only filter added to indicator library.
- **History study of overnight gap behavior on Kraken BTC pairs** (Now, KRAKEN, doc): Paper-only analysis of public historical ticks.
- **Add maximum adverse excursion tracking to paper position sizing tests** (Now, KRAKEN, test): Paper-only unit tests for risk module.
- **Refine paper fitness with profit-factor weighting term** (Now, KRAKEN, code): Paper-only tweak to multi-objective evolve.
- **Paper backtest of mean-reversion strategy using Bollinger %B** (Now, KRAKEN, code): Paper-only strategy addition to existing harness.
- **Implement Kelly criterion approximation for paper risk sizing** (Now, KRAKEN, code): Paper-only module chained after existing position sizing.
- **Add session-based volatility filter to paper krakenbot engine** (Now, KRAKEN, code): Paper-only regime guard using historical sessions.
- **Generate paper-only equity curve comparison report for 10 strategies** (Now, KRAKEN, doc): Automated summary using existing backtest outputs.
- **Implement matrix multiplication primitive with dimensional checks in Skynet** (Now, ENGRES, code): Language capability exercise for linear algebra in engineering apps.
- **Write linalg-based portfolio simulator in SEAL exercising matrix ops** (Now, ENGRES, code): Engineering application naming matrix and numeric features used.
- **Add basic unit-aware numeric type to AI lang stdlib with test vectors** (Now, ENGRES, code): Capability for dimensional analysis in future STEM kits.
- **Draft spec for simulation stepping API in Skynet for physics models** (Next, ENGRES, doc): Research doc naming stepping and numerics requirements.
- **Write HDL stub generator in Recon for simple gate-level netlists** (Later, ENGRES, toolchain): EDA feature exercise in CIOS language for hardware tooling.
- **Add dataset versioning helper to SEAL experiment harness** (Now, ENGRES, code): Research tooling app naming dataset features exercised.
- **Implement basic VFS inode stub in Skynet C backend** (Next, M1, code): OS milestone work after memory map parser.
- **Write test vectors for AI lang type checker on numeric literals** (Now, LANG, test): Language test harness addition.
- **Document SEAL journal hook interaction with Skynet kernel** (Now, LANG, doc): Interface contract for existing logging paths.
- **Add minimal testnet ERC-20 deployment checker in AI lang** (Next, SC, smart-contract): Testnet-only verification job.
- **Propose package format for SEAL hosted modules** (Next, LANG, doc): Spec for future package manager.
- **Extract scheduler priority queue into host-testable unit** (Later, M2, code): OS milestone prep work.
- **Add syntax node visitor example to Skynet source** (Now, LANG, code): Language feature illustration.
- **Write gap report template for engineering apps missing linalg** (Now, ENGRES, doc): Standard closure format for ENGRES apps.

### 2026-W49
- **Implement Fibonacci retracement levels in paper backtest engine** (Now, KRAKEN, code): Paper-only indicator for strategy screening.
- **Add volume profile analysis stub to paper krakenbot reports** (Now, KRAKEN, code): Paper-only historical study helper.
- **Extend paper evolve with multi-timeframe correlation filter** (Now, KRAKEN, code): Paper-only risk metric addition.
- **Write paper-only study of BTC order-book imbalance patterns 2026-Q2** (Now, KRAKEN, doc): Historical analysis for krakenbot fitness.
- **Add drawdown-duration metric to paper krakenbot risk module** (Now, KRAKEN, code): Paper-only extension of existing risk stubs.
- **Implement Calmar ratio in paper evolve fitness evaluation** (Now, KRAKEN, code): Paper-only performance metric.
- **Build paper walk-forward regime persistence test harness** (Now, KRAKEN, test): Paper-only validation for strategy evolution.
- **Add On-Balance Volume indicator to paper krakenbot pipeline** (Now, KRAKEN, code): Paper-only technical indicator.
- **Paper study of 2025-2026 BTC funding-rate effects on volatility** (Now, KRAKEN, doc): Historical research feeding krakenbot risk models.
- **Implement expectancy score weighting in paper fitness function** (Now, KRAKEN, code): Paper-only multi-objective evolve tweak.
- **Add maximum adverse excursion tracker to paper position simulator** (Now, KRAKEN, code): Paper-only risk reporting addition.
- **Paper-only backtest of dual-regime EMA slope filter variants** (Now, KRAKEN, test): Extended walk-forward validation.
- **Generate paper krakenbot equity-curve Monte-Carlo summary report** (Now, KRAKEN, doc): Paper-only statistical study output.
- **Draft spec for dimensionally-aware numeric literals in Skynet** (Now, ENGRES, doc): Language capability for engineering apps.
- **Implement basic matrix-vector multiply in SEAL stdlib** (Now, ENGRES, code): Exercises linalg for simulation apps.
- **Write units-aware resistor network solver in AI lang** (Now, ENGRES, code): Engineering application naming dimensional types.
- **Add simulation timestep scheduler stub to Skynet kernel** (Now, ENGRES, code): Core stepping primitive for later simulators.
- **Draft gap report template usage example for SEAL linalg apps** (Now, ENGRES, doc): Closes engineering-app feedback loop.
- **Implement HDL gate primitive emitter in AI lang for testnet** (Next, ENGRES, code): EDA feature exercised by simple circuit model.
- **Add dataset loader stub for experiment tooling in SEAL** (Next, ENGRES, code): Research tooling capability.
- **Write test harness for Skynet numeric overflow checks** (Now, LANG, test): Supports engineering numerics rigor.
- **Document SEAL package manager interface for stdlib extensions** (Now, LANG, doc): Language roadmap item.
- **Add local-VM ERC-20 deployment test vector for AI lang** (Now, SC, test): Testnet-only smart-contract verification.
- **Implement basic hardware register map reader in Skynet** (Later, ENGRES, code): Hardware interfacing primitive.
- **Draft minimal VFS syscall spec for M3 milestone** (Later, M3, doc): OS roadmap preparation.
- **Add checksum-verified toolchain entry for official Rust release** (Now, TOOLCHAIN, toolchain): Paper/testnet safe install via cios-toolchain.
- **Write sample simulation stepping example in SEAL exercising units** (Now, ENGRES, code): Engineering application naming required features.

### 2026-W49
- **Add MACD histogram filter to paper-evolve candidate screening** (Now, KRAKEN, code): paper-only extension to existing evolve pipeline, no live data.
- **Implement stochastic oscillator module for paper krakenbot backtests** (Now, KRAKEN, code): paper-only indicator addition for strategy fitness.
- **Paper study of BTC volume profile clustering 2025-2026** (Now, KRAKEN, doc): historical analysis only, no trading.
- **Extend paper risk module with correlation-aware position limits** (Now, KRAKEN, code): paper-only simulator update exercising multi-asset fitness.
- **Add drawdown-duration metric to paper-evolve reports** (Now, KRAKEN, code): extends existing fitness evaluation safely.
- **Walk-forward test of RSI+volume hybrid strategy on paper data** (Now, KRAKEN, test): uses queued backtest harness, paper only.
- **History study of overnight gap patterns on Kraken spot pairs** (Now, KRAKEN, doc): purely archival research.
- **Multi-objective fitness weighting with turnover penalty for paper evolve** (Now, KRAKEN, code): refines existing optimizer without live execution.
- **Build paper-only Monte-Carlo slippage simulator for krakenbot** (Now, KRAKEN, toolchain): synthetic data generator for backtest robustness.
- **Add ADX slope persistence check to regime filter in paper evolve** (Now, KRAKEN, code): incremental improvement on dual-EMA filter.
- **Generate paper backtest equity-curve PDF report for top candidates** (Now, KRAKEN, toolchain): offline report generation only.
- **Unit tests for paper position-sizing under volatility targeting** (Now, KRAKEN, test): expands existing risk test suite.
- **Correlation-matrix study across major pairs for paper strategy selection** (Now, KRAKEN, doc): statistical history analysis.
- **Implement Kalman-filter smoother stub for paper price series** (Now, KRAKEN, code): paper-only signal processing addition.
- **Draft numerics rigor spec for floating-point contracts in Skynet (ENGRES)** (Now, ENGRES, doc): defines precision and rounding rules exercised by engineering apps.
- **Implement matrix determinant in SEAL exercising dimensional types (ENGRES)** (Now, ENGRES, code): linalg capability written in SEAL; names units feature.
- **Write 1-D spring-mass simulation stepper in Skynet (ENGRES)** (Now, ENGRES, code): simulation stepping primitive; files gap report for vector ops.
- **Add basic HDL gate primitives stub to AI-lang for EDA tooling (ENGRES)** (Next, ENGRES, code): hardware description feature exercised by future circuit simulator.
- **Build units-aware resistor network calculator in SEAL (ENGRES)** (Now, ENGRES, code): engineering app naming dimensional analysis.
- **Specify dataset versioning contract for experiment tooling (ENGRES)** (Next, ENGRES, doc): research kit interface for CIOS languages.
- **Implement simple linear solver stub in Skynet for STEM apps (ENGRES)** (Later, ENGRES, code): linalg primitive; chained after matrix work.
- **Add syntax rule for resource-linear types to SEAL grammar** (Next, LANG, code): language capability supporting future contract safety.
- **Write minimal test harness for Skynet kernel syscall table** (Now, M0, test): host-unit test only.
- **Document SEAL journal hook interaction with OS scheduler** (Now, LANG, doc): interface spec for existing hook.
- **Add LSP hover provider skeleton for Recon** (Later, LANG, toolchain): language server extension.
- **Extract boot-time device tree walker into standalone unit test** (Next, M0, code): improves testability of early OS code.
- **Specify simulation time-step API contract for engineering apps** (Now, ENGRES, doc): enables future discrete-event simulators in CIOS languages.

### 2026-W49
- **Implement volatility targeting module for paper evolve fitness** (Now, KRAKEN, code): Paper-only risk scaling in backtests.
- **Paper study of BTC/ETH correlation decay over 2025-2026** (Now, KRAKEN, doc): Historical analysis report, no live data feeds.
- **Add maximum adverse excursion metric to paper fitness** (Now, KRAKEN, code): Paper-only drawdown statistic extension.
- **Implement dual-timeframe filter for paper strategy candidates** (Now, KRAKEN, code): Paper-only regime filter in evolve.
- **Add Calmar ratio weighting to multi-objective paper fitness** (Now, KRAKEN, code): Paper-only extension of existing ratios.
- **Paper study of overnight gap statistics on Kraken pairs** (Now, KRAKEN, doc): Historical volatility clustering analysis.
- **Implement position sizing simulator under paper leverage caps** (Now, KRAKEN, test): Unit tests for risk limits in paper engine.
- **Add Parabolic SAR indicator entry to paper library** (Now, KRAKEN, code): Paper-only technical indicator.
- **Walk-forward optimization grid search for paper strategies part A** (Now, KRAKEN, code): First half of parameter sweep harness.
- **Paper study of volume profile patterns on 2026-Q2 data** (Now, KRAKEN, doc): Research report on liquidity metrics.
- **Add profit factor and expectancy to paper reports** (Now, KRAKEN, code): Paper-only performance metric additions.
- **Implement Monte-Carlo permutation test for paper backtests part A** (Now, KRAKEN, test): First half of statistical significance harness.
- **Implement 3D vector cross-product in Skynet naming linalg feature** (Now, ENGRES, code): Exercises linear algebra capability in Skynet.
- **Add dimensional analysis units to SEAL stdlib part A** (Now, ENGRES, code): First half of units system for engineering apps.
- **Draft spec for simulation stepper in AI lang** (Now, ENGRES, doc): Defines time-step API exercised by simulators.
- **Implement basic matrix solver in Skynet for ENGRES calculator** (Next, ENGRES, code): Engineering app naming numerics and linalg.
- **Write HDL stub generator in AI lang naming EDA feature** (Later, ENGRES, code): Hardware description tooling in CIOS language.
- **Add test vectors for Skynet bytecode interpreter loop** (Now, M0, test): Matches existing interpreter work.
- **Document SEAL package manager interface contract** (Next, LANG, doc): Research doc for hosted language.
- **Implement local VM test harness for testnet ERC-20 template** (Now, SC, test): Testnet-only smart-contract verification.
- **Add LSP syntax stub for Recon language** (Later, LANG, toolchain): Tooling extension for lab scanner.
- **Write numerics rigor gap report from 2D vector simulator** (Now, ENGRES, doc): Closes gap from prior ENGRES app.
- **Prototype physics spring simulator in SEAL naming simulation** (Next, ENGRES, code): Engineering application exercising stepping.
- **Add formatter for AI lang Solidity output** (Later, SC, toolchain): Testnet contract tooling.
- **Extract boot memory map unit test into host harness part B** (Next, M0, test): Follow-on to existing extraction.
- **Define minimal dataset tooling API in Skynet** (Later, ENGRES, doc): Research tooling spec for experiments.

### 2026-W49
- **Add MACD crossover detector to paper krakenbot strategy filters** (Now, KRAKEN, code): paper-only indicator addition for evolve pipeline
- **Extend paper fitness with profit factor and expectancy metrics** (Now, KRAKEN, code): paper-only backtest metric expansion
- **Implement volume-weighted average price (VWAP) simulator for paper krakenbot** (Now, KRAKEN, code): paper-only execution model addition
- **Paper study of overnight gap patterns on major pairs 2025-2026** (Now, KRAKEN, doc): historical analysis report, paper only
- **Add correlation filter between assets to paper evolve candidate pruning** (Now, KRAKEN, code): paper-only multi-asset risk filter
- **Build Monte-Carlo scenario generator for paper position sizing tests** (Now, KRAKEN, test): paper-only stress testing harness
- **Add Ichimoku cloud indicator entry to paper krakenbot library** (Now, KRAKEN, code): paper-only technical indicator
- **Paper study of funding rate impact on perpetual strategy returns** (Now, KRAKEN, doc): historical data analysis, paper only
- **Implement session-based time filter for paper krakenbot entries** (Now, KRAKEN, code): paper-only trading hour restriction
- **Extend walk-forward runner with anchored vs rolling window comparison** (Now, KRAKEN, test): paper-only validation enhancement
- **Add Calmar ratio weighting option to paper fitness multi-objective** (Now, KRAKEN, code): paper-only fitness extension
- **Paper study of liquidity regime shifts on BTC order book depth** (Now, KRAKEN, doc): historical microstructure report, paper only
- **Implement OBV indicator and divergence detector for paper pipeline** (Now, KRAKEN, code): paper-only volume indicator
- **Add maximum adverse excursion tracking to paper backtest reports** (Now, KRAKEN, code): paper-only risk metric addition
- **Implement dimensional units checker in Skynet numerics module** (Now, ENGRES, code): language capability for engineering apps, names units feature
- **Build 3D rigid-body simulator in SEAL exercising linalg and stepping** (Now, ENGRES, code): engineering application naming linalg and simulation features
- **Add basic matrix solver primitives to Skynet stdlib for ENGRES apps** (Now, ENGRES, code): language capability unblocking simulation work
- **Draft spec for HDL gate primitives in AI lang targeting testnet SC** (Next, ENGRES, doc): hardware description feature for future EDA tooling
- **Write simple circuit simulator stub in Skynet naming HDL feature** (Later, ENGRES, code): engineering application exercising new HDL capability
- **Add dataset loader helper to SEAL for experiment tooling** (Now, ENGRES, toolchain): research tooling support for engineering apps
- **Implement local VM test harness for AI lang ERC-20 template** (Now, SC, test): testnet-only smart-contract verification
- **Extend Skynet LSP with basic hover docs for numerics types** (Next, LANG, toolchain): language server improvement for engineering use
- **Document gap report format used by ENGRES applications** (Now, ENGRES, doc): research process definition
- **Add linear algebra benchmark suite for Skynet in CI test sweep** (Next, LANG, test): validates numerics capability for ENGRES
- **Prototype units-aware calculator example in SEAL** (Now, ENGRES, code): engineering application naming units feature
- **Write M1 memory management API test vectors for Skynet C backend** (Next, M1, test): OS milestone support, host testable
- **Add simulation step scheduler stub to Skynet kernel** (Later, ENGRES, code): language capability for time-stepped engineering models
- **Draft research kit README listing exercised CIOS language features** (Now, ENGRES, doc): documents engineering application requirements

### 2026-W49
- **Implement multi-timeframe filter in paper evolve** (Now, KRAKEN, code): paper-only strategy filter using existing indicators
- **Paper study of 2025 BTC volume profile clustering** (Now, KRAKEN, doc): historical analysis safe for paper fitness tuning
- **Add Kelly criterion variant to paper position sizing tests** (Now, KRAKEN, test): extend existing risk module tests paper-only
- **Implement correlation matrix fitness term for paper evolve** (Now, KRAKEN, code): multi-asset paper backtest extension
- **History study of ETH/USDT overnight gaps 2026-Q2** (Now, KRAKEN, doc): paper-only volatility research
- **Add ADX slope persistence check to paper regime filter** (Now, KRAKEN, code): incremental paper evolve improvement
- **Walk-forward optimization of paper risk parameters** (Now, KRAKEN, test): chained subtask after existing walk-forward harness
- **Add volume-weighted average price indicator stub** (Now, KRAKEN, code): paper krakenbot library extension
- **Paper backtest of mean-reversion on simulated spreads** (Now, KRAKEN, code): safe synthetic data only
- **Extend paper fitness with maximum adverse excursion metric** (Now, KRAKEN, code): incremental to existing drawdown metrics
- **Generate paper strategy equity curve report variants** (Now, KRAKEN, toolchain): PDF generation limited to paper outputs
- **Study of 2026 flash-crash patterns on test data** (Now, KRAKEN, doc): paper-only historical review
- **Add partial profit target simulator to paper engine** (Now, KRAKEN, code): chained after trailing stop work
- **Implement 2D matrix multiply in Skynet naming linalg** (Now, ENGRES, code): exercises numerics rigor for engineering apps
- **Build 1D spring-mass simulator in SEAL naming units** (Now, ENGRES, code): simulation stepping + dimensional analysis
- **Draft HDL gate netlist emitter stub for AI lang** (Next, ENGRES, doc): EDA feature research paper-only
- **Add vector norm helpers to Skynet stdlib for linalg apps** (Now, ENGRES, code): closes gap from prior 2D simulator
- **Write dataset loader for experiment tooling in Reptilian** (Next, ENGRES, code): research tooling in CIOS language
- **Prototype linear algebra solver test in SEAL** (Later, ENGRES, test): exercises numerics for STEM kit
- **Add basic simulation stepper example to Skynet docs** (Now, ENGRES, doc): names simulation feature exercised by apps
- **Implement simple circuit simulator stub in AI lang** (Next, ENGRES, code): HDL/EDA capability + gap report
- **Extend Skynet kernel with fixed-point numerics test** (Now, LANG, test): supports ENGRES numerics roadmap
- **Draft OS M0 boot spec update for memory map** (Next, M0, doc): follows existing boot parser work
- **Add syntax stub for package manager in SEAL** (Later, LANG, toolchain): follows queued package manager job
- **Generate local chain consensus test vector set** (Now, SC, test): Reptilian testnet only
- **Document dimensional analysis rules for CIOS numerics** (Next, ENGRES, doc): language capability research

### 2026-W49
- **Add MACD indicator simulator to paper krakenbot engine** (Now, KRAKEN, code): Paper-only extension of existing indicator library for evolve fitness.
- **Implement RSI divergence detector in paper-evolve strategy evaluation** (Now, KRAKEN, code): Paper-only filter for candidate strategies using historical test data.
- **Paper study of BTC/ETH 30-day rolling correlation on 2025-2026 data** (Now, KRAKEN, doc): Historical analysis report using only public test datasets.
- **Add Calmar ratio and max-drawdown weighting to paper fitness function** (Now, KRAKEN, code): Extends existing multi-objective paper evolve without live components.
- **Implement multi-timeframe backtest runner for paper krakenbot strategies** (Now, KRAKEN, test): Paper-only harness exercising walk-forward on synthetic OHLCV.
- **Add volume-weighted average price (VWAP) simulator to paper engine** (Now, KRAKEN, code): Paper-only indicator addition for position sizing studies.
- **Paper study of overnight gap statistics on major pairs 2024-2026** (Now, KRAKEN, doc): Pure historical analysis report, no execution.
- **Implement genetic parameter tuner stub for paper evolve population** (Now, KRAKEN, code): Paper-only optimization loop using existing fitness metrics.
- **Add slippage and fee model variants to paper position simulator** (Now, KRAKEN, test): Configurable paper-only backtest extensions.
- **Paper study of volatility regime persistence on BTC 1h bars** (Now, KRAKEN, doc): Statistical report using archived testnet-style data.
- **Implement correlation-matrix filter for multi-asset paper portfolios** (Now, KRAKEN, code): Paper-only risk module addition.
- **Add stochastic oscillator and signal line to paper indicator set** (Now, KRAKEN, code): Completes common oscillator coverage for evolve.
- **Paper backtest of mean-reversion vs trend-following on 2026-Q2 data** (Now, KRAKEN, test): Comparative study using only historical paper data.
- **Extend paper evolve logging to capture per-generation indicator usage** (Now, KRAKEN, toolchain): Improves paper-only experiment traceability.
- **Implement fixed-point numeric primitives module in Skynet stdlib** (Now, ENGRES, code): Numerics rigor capability exercised by future simulation apps.
- **Add basic dimensional-analysis types to SEAL type system** (Next, ENGRES, code): Units feature for engineering calculators written in SEAL.
- **Build 2D rigid-body physics stepper example in AI lang** (Now, ENGRES, code): Simulation stepping app naming linalg and numeric features used.
- **Draft linear-algebra matrix ops spec for Skynet kernel** (Now, ENGRES, doc): Capability gap report for future EDA tooling.
- **Write minimal HDL gate-level simulator stub in SEAL** (Next, ENGRES, code): Hardware interfacing example naming language features exercised.
- **Add dataset loader and experiment harness skeleton to AI lang stdlib** (Now, ENGRES, toolchain): Research tooling for STEM apps in CIOS languages.
- **Implement simple DC motor PID controller model in Skynet** (Later, ENGRES, code): Hardware interfacing application naming simulation primitives.
- **Add test vectors for fixed-point sqrt in Skynet numeric tests** (Now, LANG, test): Validates numerics before ENGRES apps consume it.
- **Draft ERC-721 testnet mint/burn template in AI lang** (Next, SC, smart-contract): Testnet-only contract exercising AI lang generator.
- **Write unit tests for SEAL package manager manifest parser** (Next, LANG, test): Follows existing Recon test style.
- **Add basic VFS read stub to Skynet M0 memory map** (Later, M3, code): Early OS milestone extension, host-testable.
- **Document numeric precision guarantees for Skynet fixed-point ops** (Now, LANG, doc): Supports ENGRES numerics roadmap.
- **Add LSP hover provider skeleton for SEAL syntax** (Next, LANG, toolchain): Language server feature for hosted stdlib.

### 2026-W49
- **Paper study of BTC funding rate impact on intraday volatility clustering** (Now, KRAKEN, doc): Historical analysis using public data only, no live feeds.
- **Implement multi-objective Pareto front tracking in paper evolve** (Now, KRAKEN, code): Extends fitness evaluation for strategy candidates on paper data.
- **Add volume-weighted average price deviation metric to paper risk module** (Now, KRAKEN, code): Paper-only backtest metric addition.
- **Paper-only study of 2026-Q2 order-book imbalance persistence** (Now, KRAKEN, doc): Uses archived public tick data for analysis.
- **Extend paper walk-forward with regime-aware window sizing** (Now, KRAKEN, test): Builds on existing harness for paper strategies.
- **Add On-Balance Volume indicator stub to paper krakenbot engine** (Now, KRAKEN, code): Paper-only technical indicator for backtests.
- **Historical paper study of cross-asset lead-lag effects on Kraken pairs** (Now, KRAKEN, doc): Analysis of public historical series only.
- **Implement Calmar ratio variant with custom window in paper fitness** (Now, KRAKEN, code): Paper evolve extension, no live components.
- **Paper backtest harness for mean-reversion strategy family** (Now, KRAKEN, test): Walk-forward validation on archived data.
- **Add commodity channel index to paper indicator library** (Now, KRAKEN, code): Extends existing paper krakenbot indicators.
- **Paper-only Monte Carlo permutation test for strategy robustness** (Now, KRAKEN, code): Applied to historical paper backtest outputs.
- **Extend paper risk module with Kelly fraction approximation** (Now, KRAKEN, code): Simulation-only sizing helper.
- **Paper study of volatility term structure on major pairs 2026-Q3** (Now, KRAKEN, doc): Uses public historical option and spot data.
- **Add units-aware numeric literals to AI lang stdlib with test vectors** (Now, ENGRES, code): Exercises dimensional analysis for engineering apps.
- **Implement basic matrix inversion in SEAL linalg module** (Now, ENGRES, code): Written in SEAL; names required numeric features.
- **Draft gap report for simulation timestep precision in Skynet** (Now, ENGRES, doc): Filed by resistor network solver app.
- **Write resistor-capacitor circuit simulator in AI lang** (Now, ENGRES, code): Uses units and numerics; produces gap reports.
- **Add dimensionally-checked vector dot product to Skynet stdlib** (Next, ENGRES, code): Supports future linalg engineering applications.
- **Implement simple HDL netlist emitter stub in AI lang** (Next, ENGRES, code): Exercises language features for EDA tooling.
- **Write design spec for linear resource types in testnet SC contracts** (Later, SC, doc): Paper design only, no deployment.
- **Add kernel journal hook test vectors for Skynet** (Now, LANG, test): Matches existing syscall stub style.
- **Draft SEAL package manager interface contract** (Next, LANG, doc): Supports hosted language roadmap.
- **Implement basic bytecode loop test harness for Skynet M0** (Now, M0, test): Host-unit testable only.
- **Add LSP syntax stub extension for Recon** (Later, LANG, toolchain): Paper-only language server work.
- **Extract boot memory map unit tests into host runner** (Next, M0, test): Follows existing parser extraction.
- **Document AI lang type-checker edge cases for stdlib numerics** (Now, LANG, doc): Supports ENGRES numeric work.

### 2026-W49
- **Implement RSI divergence detection in paper evolve** (Now, KRAKEN, code): Paper-only extension to backtest engine.
- **Paper study of order book depth imbalance on ETH/USDT** (Now, KRAKEN, doc): Historical analysis using paper data only.
- **Add maximum drawdown recovery time metric to fitness** (Now, KRAKEN, code): Paper-only risk metric for evolve.
- **Extend paper backtest with slippage simulation model** (Now, KRAKEN, code): Configurable paper slippage for strategies.
- **Write unit tests for paper position manager volatility scaling** (Now, KRAKEN, test): Paper-only tests matching existing risk style.
- **Generate report on 2026-Q2 correlation between BTC and altcoins** (Now, KRAKEN, doc): Paper data study of asset correlations.
- **Implement Ichimoku cloud simulator for paper strategies** (Now, KRAKEN, code): Paper-only indicator and backtest component.
- **Add volume-weighted average price (VWAP) to indicator set** (Now, KRAKEN, code): Paper-only addition to krakenbot library.
- **Paper-only study of funding rate impact on strategy returns** (Now, KRAKEN, doc): Analysis using simulated historical data.
- **Optimize paper evolve with genetic algorithm parameter tuning** (Now, KRAKEN, code): Paper-only fitness improvement.
- **Add Kelly criterion position sizing variant for paper risk** (Now, KRAKEN, code): Paper-only risk module extension.
- **Historical analysis of flash crash patterns in test data** (Now, KRAKEN, doc): Paper data study for strategy robustness.
- **Implement stochastic oscillator in paper backtest engine** (Now, KRAKEN, code): Paper-only technical indicator.
- **Implement vector dot product in SEAL with units** (Now, ENGRES, code): Exercises units feature in SEAL stdlib.
- **Draft spec for matrix inversion in Skynet numerics** (Now, ENGRES, doc): Numerics capability gap for linalg apps.
- **Write resistor network solver extension with simulation step** (Now, ENGRES, code): Simulation stepping in AI lang.
- **Add dimensional analysis test vectors for AI lang** (Now, ENGRES, test): Test vectors for units feature.
- **Simulate simple RC circuit in SEAL** (Next, ENGRES, code): Engineering app exercising simulation and numerics.
- **Gap report for linalg missing ops in Skynet** (Now, ENGRES, doc): Filed by engineering app using matrix ops.
- **Implement basic FFT stub in AI lang for signal processing** (Next, ENGRES, code): Numerics and simulation feature exercise.
- **Engineering app: units-aware calculator in SEAL** (Now, ENGRES, code): Names units and linalg features exercised.
- **Add syntax highlighter stub for SEAL** (Now, LANG, code): Toolchain support for language work.
- **Document Skynet kernel syscall interface** (Now, LANG, doc): Supports ongoing M0 kernel work.
- **Write test for AI lang type inference** (Now, LANG, test): Type-checker edge cases on testnet-safe code.
- **Add deployment script test for local VM** (Now, SC, test): Paper/testnet SC verification harness.
- **Add formatter config for Skynet via toolchain** (Later, LANG, toolchain): Allowed cios-toolchain install only.

### 2026-W49
- **Add MACD histogram divergence detector to paper krakenbot evolve** (Now, KRAKEN, code): paper-only indicator addition for fitness evaluation
- **Implement paper-only study of BTC funding rate skew 2026-Q2** (Now, KRAKEN, doc): historical analysis using public data only
- **Extend paper evolve with stochastic RSI filter module** (Now, KRAKEN, code): paper-only strategy component for backtests
- **Add volume-weighted average price (VWAP) deviation metric to paper reports** (Now, KRAKEN, code): paper-only risk and fitness helper
- **Write walk-forward test harness extension for multi-asset paper portfolios** (Now, KRAKEN, test): paper-only validation runner
- **Paper study of order-book imbalance persistence on ETH/USDT** (Now, KRAKEN, doc): historical pattern analysis, testnet safe
- **Add On-Balance Volume (OBV) slope filter to paper evolve fitness** (Now, KRAKEN, code): paper-only indicator extension
- **Implement paper krakenbot position sizing under volatility targeting** (Now, KRAKEN, code): paper-only risk module update
- **Generate paper-only report on 2026-Q3 correlation breakdowns** (Now, KRAKEN, doc): public data study for strategy research
- **Add Ichimoku cloud breakout signals to paper indicator library** (Now, KRAKEN, code): paper-only backtest feature
- **Paper study of weekend gap effects on crypto volatility clustering** (Now, KRAKEN, doc): historical analysis, no live data
- **Implement dual-timeframe RSI confluence filter for paper evolve** (Now, KRAKEN, code): paper-only strategy component
- **Add Calmar ratio variant with custom drawdown window to paper reports** (Now, KRAKEN, code): paper-only fitness helper
- **Write unit tests for paper krakenbot regime filter edge cases** (Now, KRAKEN, test): paper-only test coverage
- **Paper study of liquidation cascade patterns on BTC 2025-2026** (Now, KRAKEN, doc): public historical data analysis only
- **Add dimensionally-aware numeric literals to Skynet stdlib with test vectors** (Now, ENGRES, code): language capability for engineering numerics
- **Implement basic matrix inversion routine in SEAL linalg module** (Now, ENGRES, code): exercises SEAL matrix ops for simulation apps
- **Draft gap report for units support in AI lang resistor network solver** (Now, ENGRES, doc): closes engineering app gap
- **Write simulation timestep integrator stub in Skynet kernel** (Next, ENGRES, code): supports future physics-style engineering apps
- **Add HDL netlist emitter stub to AI lang for EDA tooling** (Later, ENGRES, code): language feature for hardware engineering
- **Implement basic linear solver in SEAL with gap report for sparse matrices** (Now, ENGRES, code): engineering application naming linalg feature
- **Add test vectors for Skynet simulation scheduler under load** (Next, ENGRES, test): validates engineering timestep capability
- **Document AI lang numeric literal syntax for dimensional analysis** (Now, LANG, doc): supports ENGRES numerics work
- **Write Recon language formatter skeleton with unit tests** (Next, LANG, toolchain): paper-only toolchain job
- **Extract Skynet boot parser into host unit test module part A** (Now, M0, code): follows existing extract pattern
- **Add SEAL package manager manifest validator** (Later, LANG, toolchain): unblocks hosted language milestone

### 2026-W49
- **Add MACD histogram divergence detector to paper krakenbot indicator set** (Now, KRAKEN, code): Paper-only extension of existing evolve pipeline, no live data feeds.
- **Implement paper-only Kelly criterion position sizing variant for krakenbot risk module** (Now, KRAKEN, code): Backtest-safe simulation of fractional sizing under historical volatility.
- **Paper study of 2026-Q4 BTC funding-rate skew effects on krakenbot strategies** (Now, KRAKEN, doc): Historical analysis using public test data only.
- **Extend paper evolve with volume-weighted average price filter** (Now, KRAKEN, code): Adds VWAP-based regime gate to existing walk-forward harness.
- **Add maximum adverse excursion metric to paper krakenbot fitness reports** (Now, KRAKEN, code): Purely offline calculation on backtest equity curves.
- **Paper backtest of dual-timeframe RSI confluence rule for krakenbot** (Now, KRAKEN, test): Walk-forward validation on synthetic and historical paper data.
- **History study of 2025-2026 order-book imbalance persistence on BTC** (Now, KRAKEN, doc): Paper-only statistical summary, no trading execution.
- **Implement stochastic oscillator crossover filter in paper evolve** (Now, KRAKEN, code): Extends indicator library for fitness evaluation only.
- **Add Calmar-to-Sortino ratio composite to paper krakenbot reports** (Now, KRAKEN, code): Offline metric computation on existing backtest outputs.
- **Paper study of overnight gap clustering patterns for krakenbot strategies** (Now, KRAKEN, doc): Uses public historical datasets only.
- **Extend paper risk module with correlation-adjusted drawdown limit** (Now, KRAKEN, code): Simulation-only enforcement inside walk-forward runner.
- **Add Ichimoku cloud filter stub to paper krakenbot evolve** (Now, KRAKEN, code): Indicator addition for offline strategy testing.
- **Paper-only multi-objective Pareto front visualizer for krakenbot fitness** (Now, KRAKEN, toolchain): Generates static plots from backtest logs.
- **History study of 2026 flash-crash recovery times on test data** (Now, KRAKEN, doc): Pure archival analysis, no execution.
- **Implement Donchian channel breakout detector for paper krakenbot** (Now, KRAKEN, code): Adds to existing indicator library for evolve runs.
- **Add dimensionally-aware fixed-point numeric literals to Skynet** (Now, ENGRES, code): Exercises units feature; produces gap report for linalg apps.
- **Write resistor-network solver with unit checking in SEAL stdlib** (Now, ENGRES, code): Application names required numeric and simulation features.
- **Implement basic timestep scheduler with dimensional time units in AI lang** (Now, ENGRES, code): Simulator stepping primitive; files gap report on matrix ops.
- **Draft spec for linear-algebra matrix type with units in Skynet** (Next, ENGRES, doc): Research doc naming required language capabilities.
- **Build simple DC-circuit simulator exercising SEAL numeric literals** (Next, ENGRES, code): Application written in SEAL; closes prior gap reports.
- **Add test vectors for dimensionally-safe vector dot product in AI lang** (Now, ENGRES, test): Verifies units feature on remote T4 backend.
- **Write minimal HDL stub generator in AI lang for testnet EDA tooling** (Later, ENGRES, code): Exercises language numerics; paper-only output.
- **Implement kernel journal hook example in Skynet source** (Now, LANG, code): Small addition to existing language tree.
- **Draft interface spec between SEAL logging and CIOS journal** (Now, LANG, doc): Research doc, no code changes.
- **Add unit-test harness skeleton for Skynet bytecode interpreter** (Next, M0, test): Host-testable only, follows existing test style.
- **Write minimal ERC-20 template test vectors for local VM** (Now, SC, smart-contract): Testnet verification only, no deployment.
- **Add LSP syntax stub for SEAL language server** (Next, LANG, toolchain): Paper spec and skeleton, remote first.
- **Extract boot memory map unit test into host harness** (Now, M0, test): Matches existing Recon test runner style.

### 2026-W49
- **Implement paper-only maximum drawdown duration tracker in krakenbot risk module** (Now, KRAKEN, code): Extends existing risk metrics without live execution.
- **Paper study of 2026 BTC funding-rate impact on intraday volatility clustering** (Now, KRAKEN, doc): Historical analysis using public test data only.
- **Extend paper krakenbot fitness with Calmar-Sortino composite score** (Now, KRAKEN, code): Multi-objective weighting update for evolve runs.
- **Build paper-only order-book imbalance backtest harness for krakenbot** (Now, KRAKEN, test): Uses simulated feeds; no real orders or keys.
- **Add stochastic oscillator and %K/%D crossover to paper indicator suite** (Now, KRAKEN, code): Pure addition to existing library for strategy evolution.
- **Generate 2026-Q4 implied volatility surface report from paper data** (Now, KRAKEN, doc): Offline historical study only.
- **Implement volume-weighted average price (VWAP) deviation metric for paper risk** (Now, KRAKEN, code): Extends position sizing under simulated constraints.
- **Add multi-timeframe EMA ribbon filter to paper evolve candidate pipeline** (Now, KRAKEN, code): Chained walk-forward safe improvement.
- **Paper study of BTC order-flow toxicity patterns 2025-2026** (Now, KRAKEN, doc): Uses public dataset snapshots only.
- **Write unit tests for paper krakenbot stop-loss simulation under slippage** (Now, KRAKEN, test): Matches existing test style for risk module.
- **Automate paper-only equity curve PDF export from krakenbot backtests** (Now, KRAKEN, toolchain): Uses allowed local tools; no external services.
- **Add unit-aware numeric literals and dimensional checks to AI lang stdlib** (Now, ENGRES, code): Exercises numerics rigor; files gap report for linalg apps.
- **Implement basic matrix multiply and vector norm in SEAL linalg module** (Now, ENGRES, code): Written in SEAL; names required language features.
- **Draft simulation timestep scheduler spec for Skynet kernel** (Now, ENGRES, doc): Supports engineering simulation stepping.
- **Write sample rigid-body physics stepper in Skynet exercising new numerics** (Next, ENGRES, code): Application names units and simulation features exercised.
- **Add HDL gate-level netlist emitter stub to AI lang for EDA tooling** (Next, ENGRES, code): Paper-only; targets future hardware interfacing.
- **Implement dataset loader and experiment harness in SEAL stdlib** (Now, ENGRES, code): Research tooling; closes gap from prior engineering apps.
- **Extend Skynet bytecode interpreter with basic floating-point ops** (Now, M0, code): Supports numerics needed by ENGRES apps.
- **Write minimal test vectors for SEAL package manager edge cases** (Next, LANG, test): Paper-safe; follows existing test style.
- **Draft interface spec for AI lang type-checker with units extension** (Now, LANG, doc): Research doc; no implementation yet.
- **Document SEAL journal hook contract for kernel syscall examples** (Now, LANG, doc): Matches existing doc style; additive only.
- **Extract host-testable memory map unit from Skynet boot code** (Now, M0, code): Follows prior extraction pattern.
- **Propose linear resource type design sketch for future CIOS contracts** (Later, FUTURE, doc): Pure research; no implementation.
- **Add basic LSP syntax stub for Recon language** (Later, LANG, toolchain): Paper-only; follows existing LSP skeleton work.

### 2026-W49
- **Add Parabolic SAR indicator to paper krakenbot library** (Now, KRAKEN, code): Paper-only extension of existing indicator set for evolve fitness.
- **Implement Monte-Carlo permutation test for paper backtests part B** (Now, KRAKEN, test): Extend prior part A with additional scenario coverage, paper only.
- **Paper study of intraday seasonality patterns on ETH/USDT 2025-2026** (Now, KRAKEN, doc): Historical analysis report using public data, no live elements.
- **Add stochastic oscillator crossover filter to paper evolve pruning** (Now, KRAKEN, code): Paper-only strategy filter addition.
- **Extend paper position sizing tests with Kelly criterion variants** (Now, KRAKEN, test): Simulated risk module tests, paper/testnet safe.
- **Add Donchian channel breakout detector to paper krakenbot strategy** (Now, KRAKEN, code): Paper evolve candidate enhancement.
- **Implement multi-timeframe alignment check for paper backtest reports** (Now, KRAKEN, code): Substantial paper-only backtest module addition.
- **Paper study of slippage impact on high-frequency strategy variants** (Now, KRAKEN, doc): Simulated historical analysis, no execution.
- **Add commodity channel index (CCI) to paper krakenbot indicators** (Now, KRAKEN, code): Library extension for evolve, paper only.
- **Build synthetic data generator for rare regime testing in paper evolve** (Now, KRAKEN, toolchain): Offline data tool for fitness evaluation.
- **Add maximum drawdown duration metric to paper krakenbot reports** (Now, KRAKEN, code): Report enhancement, paper safe.
- **Walk-forward optimization grid search for paper strategies part B** (Now, KRAKEN, test): Chained extension of part A, paper only.
- **Paper study of weekend gap effects on BTC pairs 2024-2026** (Now, KRAKEN, doc): Historical volatility clustering analysis.
- **Implement basic matrix solver extension in Skynet stdlib for linear systems** (Now, ENGRES, code): Numerics capability exercised by future simulation apps.
- **Add dimensional units checker usage example in 2D vector simulator** (Now, ENGRES, code): Engineering app written in Skynet naming units feature.
- **Draft gap report for missing linalg primitives from ENGRES matrix app** (Now, ENGRES, doc): Filed by engineering application per strategy doc.
- **Implement simple ODE stepper in SEAL for physics simulation** (Next, ENGRES, code): Simulation stepping capability in SEAL, paper safe.
- **Write dataset loader primitive for experiment tooling in Skynet** (Now, ENGRES, code): Research tooling exercised by STEM kit application.
- **Add test harness for Skynet numerics edge cases** (Next, LANG, test): Unit tests matching existing style.
- **Document Skynet boot sequence for M0 milestone** (Now, M0, doc): OS milestone doc, paper safe.
- **Implement basic VFS stub interface in Skynet C backend** (Later, M3, code): Early OS milestone work, test only.
- **Add package formatter skeleton for SEAL** (Next, LANG, toolchain): Language toolchain job.
- **Write unit tests for AI lang type inference on testnet contracts** (Now, SC, test): Local VM test harness.
- **Extend Recon scanner with static analysis pass** (Later, LANG, code): Lab environment tool.
- **Draft engineering research strategy update for numerics apps** (Now, ENGRES, doc): Research/doc job, auto-accept.

### 2026-W49
- **Implement stochastic oscillator in paper evolve fitness** (Now, KRAKEN, code): Extend paper krakenbot indicators without live data.
- **Paper study of BTC/USDT volume profile clustering 2026-Q2** (Now, KRAKEN, doc): Historical analysis report for krakenbot risk tuning.
- **Add VaR metric to paper krakenbot risk module** (Now, KRAKEN, code): Paper-only value-at-risk calculation for backtests.
- **Write unit tests for paper krakenbot position correlation** (Now, KRAKEN, test): Test harness for simulated risk limits only.
- **Historical study of 2026-Q3 funding rate impact on paper positions** (Now, KRAKEN, doc): Paper report on krakenbot position sizing effects.
- **Implement multi-objective Pareto front in paper fitness** (Now, KRAKEN, code): Extend evolve with paper-only Pareto optimization.
- **Add Bollinger Band squeeze detector to paper pipeline** (Now, KRAKEN, code): Paper krakenbot indicator for volatility regime.
- **Paper backtest harness for krakenbot mean-reversion variants** (Now, KRAKEN, test): Walk-forward safe test on historical paper data.
- **Fitness weighting study for paper krakenbot drawdown vs return** (Now, KRAKEN, doc): Research note on evolve objective tuning.
- **Add ADX filter extension to existing paper regime code** (Now, KRAKEN, code): Incremental paper-only filter improvement.
- **Generate paper equity curve statistics report for Q3 strategies** (Now, KRAKEN, toolchain): Automated PDF export from krakenbot backtests only.
- **Add matrix multiply primitive to Skynet numerics stdlib** (Now, ENGRES, code): Exercises linalg for future engineering simulators.
- **Implement basic linear solver stub in SEAL for simulation apps** (Now, ENGRES, code): Paper-only numerics feature exercised by rigid-body app.
- **Write sample circuit simulator in AI lang using new units** (Now, ENGRES, code): EDA-style app naming dimensional analysis feature.
- **Draft units-aware vector type spec for Skynet** (Next, ENGRES, doc): Research doc for linalg and simulation roadmap.
- **Add dataset experiment logger to SEAL stdlib** (Now, ENGRES, code): Tooling for engineering research apps in SEAL.
- **Extend AI lang type checker with simple dimensional checks** (Next, LANG, code): Language capability for ENGRES numerics apps.
- **Write Skynet boot VFS stub design note** (Later, M3, doc): OS milestone planning doc.
- **Add LSP hover provider skeleton for SEAL** (Next, LANG, toolchain): Language server extension for hosted lang.
- **Draft HDL netlist roundtrip test for AI lang EDA stub** (Now, ENGRES, test): Test for engineering app feature gap closure.
- **Add simple simulation stepper harness in Skynet** (Next, ENGRES, code): Exercises numerics and stepping for physics apps.
- **Document AI lang 1.0 vs 1.1 compiler differences** (Now, LANG, doc): Research doc for language decision.
- **Add local VM test harness for testnet SC deployment** (Now, SC, test): Paper/testnet only smart-contract verification.
- **Write minimal linalg benchmark in SEAL exercising matrix ops** (Later, ENGRES, code): Engineering application naming new language features.

### 2026-W49
- **Add MACD histogram crossover filter to paper-evolve strategy pool** (Now, KRAKEN, code): paper-only extension of existing indicator library for evolve fitness.
- **Implement volume-weighted average price (VWAP) deviation metric in paper krakenbot reports** (Now, KRAKEN, code): paper-only addition to backtest summary output.
- **Extend paper position sizing with Kelly criterion variant under volatility scaling** (Now, KRAKEN, code): paper-only risk module update for evolve candidates.
- **Paper study of 2026-Q4 BTC funding-rate regime shifts on intraday returns** (Now, KRAKEN, doc): historical analysis using only archived test data.
- **Add stochastic oscillator signal line crossover to paper indicator suite** (Now, KRAKEN, code): paper-only library addition for walk-forward tests.
- **Implement multi-timeframe EMA alignment filter for paper strategy evolution** (Now, KRAKEN, code): paper-only enhancement to regime detection.
- **Paper study of order-book imbalance persistence on ETH/USDT 2025-2026** (Now, KRAKEN, doc): offline historical pattern report.
- **Add maximum drawdown duration statistic to paper backtest harness** (Now, KRAKEN, code): paper-only metric extension for fitness evaluation.
- **Implement correlation-based pair filter for multi-asset paper evolve runs** (Now, KRAKEN, code): paper-only addition to candidate generation pipeline.
- **Paper study of weekend gap effects on BTC volatility clustering** (Now, KRAKEN, doc): analysis limited to archived testnet-style data.
- **Add parabolic SAR trailing logic simulator to paper krakenbot engine** (Now, KRAKEN, code): paper-only stop management feature.
- **Extend paper fitness with Calmar ratio under walk-forward windows** (Now, KRAKEN, code): paper-only risk-adjusted metric addition.
- **Paper study of liquidity sweep patterns around major news events 2026** (Now, KRAKEN, doc): offline historical review using public archives.
- **Implement session-based volume profile indicator for paper evolve** (Now, KRAKEN, code): paper-only feature for intraday strategy filtering.
- **Implement fixed-point matrix multiply with dimensional units in Skynet** (Now, ENGRES, code): exercises numerics and units; writes gap report for missing linalg ops.
- **Draft spec for resistor network solver using AI-lang units** (Now, ENGRES, doc): engineering application naming required language features.
- **Write sample linear-algebra solver in SEAL exercising matrix types** (Next, ENGRES, code): application names linalg and units features exercised.
- **Document numeric precision rules for Skynet fixed-point HDL export** (Now, LANG, doc): supports future EDA tooling.
- **Add basic test harness for AI-lang type checker on numeric literals** (Now, LANG, test): paper-only, exercises existing compiler.
- **Implement LSP hover stub for SEAL stdlib logging hooks** (Next, LANG, toolchain): extends existing LSP work.
- **Extract boot memory map unit test into host-only harness** (Now, M0, test): matches existing M0 style.
- **Write design note for dimensional analysis in CIOS numerics** (Now, ENGRES, doc): closes gap from prior engineering apps.
- **Add package manager interface skeleton for SEAL** (Later, LANG, code): follows queued roadmap order.
- **Draft gap report for simulation stepping primitives in Skynet** (Now, ENGRES, doc): filed by planned engineering simulator app.
- **Implement basic bytecode loop test vectors for Skynet kernel** (Next, M0, test): paper-only unit tests.
- **Document interface between Recon scanner and SEAL journal** (Later, LANG, doc): supports future lab tooling.

### 2026-W49
- **Paper Kraken: Add MACD histogram divergence detector to evolve fitness** (Now, KRAKEN, code): paper-only indicator extension for strategy evolution, no live data.
- **Paper Kraken: Implement volume-weighted average price (VWAP) simulator in backtest engine** (Now, KRAKEN, code): paper-only addition to existing walk-forward harness.
- **Paper Kraken: Extend risk module with maximum drawdown circuit breaker test** (Now, KRAKEN, test): unit tests on simulated historical series only.
- **Paper Kraken: History study of 2026-Q4 BTC funding-rate regime shifts** (Now, KRAKEN, doc): paper-only analysis of public data patterns.
- **Paper Kraken: Add RSI divergence filter to candidate strategy generator** (Now, KRAKEN, code): paper evolve improvement using existing indicator library.
- **Paper Kraken: Multi-objective fitness Pareto front visualizer for evolve runs** (Now, KRAKEN, toolchain): paper-only reporting tool, no trading execution.
- **Paper Kraken: Stochastic oscillator crossover backtest variant study** (Now, KRAKEN, test): walk-forward validation on historical test vectors.
- **Paper Kraken: Implement Kelly criterion position sizing simulator** (Now, KRAKEN, code): paper risk module extension with Monte-Carlo paths.
- **Paper Kraken: 2025-2026 order-book imbalance pattern report** (Now, KRAKEN, doc): paper-only historical study.
- **Paper Kraken: Add Ichimoku cloud filter to evolve population** (Now, KRAKEN, code): paper-only indicator addition.
- **Paper Kraken: Fitness function ablation study on Sharpe vs Calmar** (Now, KRAKEN, test): paper-only comparative backtests.
- **Paper Kraken: On-balance volume trend persistence metric** (Now, KRAKEN, code): new paper indicator for evolve pipeline.
- **Paper Kraken: Bootstrap confidence interval generator for backtest metrics** (Now, KRAKEN, toolchain): paper-only statistical reporting helper.
- **ENGRES: Skynet resistor network solver with dimensional units (part A: type spec)** (Now, ENGRES, code): language capability exercise naming units feature.
- **ENGRES: AI-lang matrix multiplication simulator with fixed-point numerics** (Now, ENGRES, code): engineering app exercising numerics rigor.
- **ENGRES: SEAL linear-algebra gap report closure for simulation stepping** (Now, ENGRES, doc): closes gap from prior engineering app.
- **Skynet: Fixed-point sqrt implementation with precision test harness** (Now, M0, code): numerics capability for later ENGRES apps.
- **AI lang: HDL gate-level netlist emitter stub for testnet SC** (Next, SC, code): EDA feature exercise, testnet only.
- **SEAL: Dataset loader API for experiment tooling (part A)** (Now, ENGRES, code): research tooling capability in CIOS language.
- **Recon: Add unit test for kernel syscall journal example** (Now, LANG, test): matches existing Skynet stub style.
- **Skynet: Basic simulation stepper skeleton with time-unit checks** (Next, ENGRES, code): engineering application exercising stepping.
- **AI lang: Vesting schedule calculator example in stdlib** (Next, LANG, code): small engineering app naming numeric features.
- **SEAL: Dimensional analysis rule checker prototype** (Later, ENGRES, code): language capability for future resistor solvers.
- **Write numeric precision guarantee doc for SEAL fixed-point ops** (Now, LANG, doc): extends prior Skynet numeric docs.
- **Skynet: Linalg matrix multiply unit test with unit annotations** (Next, ENGRES, test): closes gap from matrix type spec.
- **AI lang: Type-checker harness extension for units literals** (Later, LANG, toolchain): supports upcoming ENGRES numerics work.

### 2026-W49
- **Paper Kraken: Add MACD histogram divergence detector to evolve indicators** (Now, KRAKEN, code): paper-only indicator extension for fitness evaluation
- **Paper Kraken: Extend fitness with maximum drawdown penalty term** (Now, KRAKEN, code): paper-only multi-objective weighting update
- **Paper Kraken: History study of 2026-Q4 BTC order-book imbalance patterns** (Now, KRAKEN, doc): paper-only volatility clustering research
- **Paper Kraken: Add RSI divergence filter to regime detection** (Now, KRAKEN, code): paper-only evolve strategy improvement
- **Paper Kraken: Unit tests for paper position sizing under volatility scaling** (Now, KRAKEN, test): paper-only risk module coverage
- **Paper Kraken: Walk-forward backtest of dual-timeframe EMA crossover** (Now, KRAKEN, test): paper-only harness extension with new strategy
- **Paper Kraken: Add stochastic oscillator crossover signals to indicator library** (Now, KRAKEN, code): paper-only evolve fitness input
- **Paper Kraken: Implement Kelly criterion sizing variant for paper backtests** (Now, KRAKEN, code): paper-only risk module addition
- **Paper Kraken: Fitness ablation study on indicator weighting schemes** (Now, KRAKEN, test): paper-only optimization diagnostics
- **Paper Kraken: Add funding-rate adjusted return metric to reports** (Now, KRAKEN, code): paper-only metric extension
- **Paper Kraken: Simulate slippage model for high-frequency paper strategies** (Now, KRAKEN, code): paper-only execution realism addition
- **Paper Kraken: History study of weekend gap effects on BTC futures** (Now, KRAKEN, doc): paper-only seasonal pattern report
- **ENGRES: Implement fixed-point arithmetic module in SEAL with unit tags** (Now, ENGRES, code): exercises numerics rigor and dimensional analysis
- **ENGRES: Build resistor network solver in Skynet exercising matrix ops** (Now, ENGRES, code): names linalg and units features exercised
- **ENGRES: Add simulation stepper with event queue to AI lang stdlib** (Now, ENGRES, code): exercises simulation stepping capability
- **ENGRES: Draft gap report for HDL netlist export from SEAL** (Next, ENGRES, doc): identifies missing EDA language feature
- **Skynet: Add basic floating-point vector type to kernel** (Now, LANG, code): supports future numerics work
- **SEAL: Implement dimensional analysis checker stub** (Next, LANG, code): unblocks ENGRES engineering apps
- **AI lang: Extend type checker with simple physical units** (Now, LANG, code): prerequisite for resistor solver
- **Recon: Add minimal experiment logging helper to test harness** (Later, LANG, toolchain): supports dataset tooling
- **Write minimal units test vectors for SEAL matrix module** (Now, LANG, test): validates dimensional types
- **Document simulation scheduler interface for Skynet** (Next, LANG, doc): supports future stepping work
- **Add linalg norm test harness exercising SEAL types** (Now, ENGRES, test): closes gap from prior matrix work
- **OS: Extract VFS stub interface spec** (Later, M3, doc): early milestone planning only

### 2026-W49
- **Paper Kraken: Extend walk-forward backtest with volatility regime buckets** (Now, KRAKEN, test): Paper-only cross-validation refinement using historical BTC data.
- **Paper Kraken: History study of 2026-Q4 funding rate skew on ETH pairs** (Now, KRAKEN, doc): Paper-only analysis of volatility clustering patterns.
- **Paper Kraken: Add RSI divergence filter to paper-evolve candidate pruning** (Now, KRAKEN, code): Paper-only indicator for fitness evaluation.
- **Paper Kraken: Multi-objective fitness with drawdown penalty weighting** (Now, KRAKEN, code): Paper-only evolve improvement; no real orders.
- **Paper Kraken: Generate synthetic order-book replay dataset for backtests** (Now, KRAKEN, toolchain): Paper-only data tooling for strategy testing.
- **Paper Kraken: Add volume-weighted average price slippage model to simulator** (Now, KRAKEN, code): Paper-only risk simulation extension.
- **Paper Kraken: Study of overnight gap effects on intraday paper strategies** (Now, KRAKEN, doc): Paper-only historical report.
- **Paper Kraken: Walk-forward optimization with expanding window for fitness** (Now, KRAKEN, test): Paper-only backtest harness refinement.
- **Paper Kraken: Add stochastic oscillator crossover signals to indicator lib** (Now, KRAKEN, code): Paper-only technical indicator.
- **Paper Kraken: Fitness ablation study on Sharpe vs Calmar ratio balance** (Now, KRAKEN, doc): Paper-only research report.
- **Paper Kraken: Implement partial fill simulation in paper position manager** (Now, KRAKEN, code): Paper-only execution modeling.
- **ENGRES: Matrix inversion routine in SEAL exercising dimensional units** (Now, ENGRES, code): Engineering app in SEAL naming linalg + units features; gap report filed.
- **ENGRES: Resistor network solver in AI lang with automatic unit checking** (Now, ENGRES, code): STEM app exercising numerics rigor; produces gap report for type system.
- **ENGRES: Basic ODE stepper simulator in Skynet for control systems** (Now, ENGRES, code): Simulation app naming stepping and linalg capabilities.
- **ENGRES: HDL gate-level netlist emitter stub in SEAL for EDA tooling** (Next, ENGRES, code): Hardware interfacing feature exercised by netlist generator app.
- **ENGRES: Dataset loader with experiment metadata in AI lang research kit** (Now, ENGRES, toolchain): Experiment tooling app; names dataset features.
- **ENGRES: Vectorized linear solver test harness in SEAL** (Now, ENGRES, test): Linalg application closing prior gap report.
- **Skynet: Add typed syscall interface for simulation timers** (Next, M1, code): OS milestone unblocked by ENGRES simulation work.
- **SEAL: Minimal dimensional type checker extension spec** (Now, LANG, doc): Language capability research for numerics.
- **AI lang: Add compile-time unit annotation for numeric literals** (Next, LANG, code): Language feature for engineering apps.
- **Toolchain: Add allowed pytest plugin via cios-toolchain for paper tests** (Now, TOOLCHAIN, toolchain): Paper-only; stays under disk budget.
- **Recon: Extend static test sweep with SEAL package edge cases** (Later, LANG, test): Language test harness.
- **ENGRES: Gap report closure for linalg norm in Skynet scheduler** (Now, ENGRES, doc): Closes prior engineering app gap.
- **Skynet: Kernel event loop stub for simulation stepping** (Next, M0, code): Unblocks ENGRES simulation apps.

### 2026-W49
- **Implement multi-timeframe EMA alignment filter for paper evolve** (Now, KRAKEN, code): Adds regime gate to candidate strategy evaluation.
- **Extend paper position sizing with volatility-targeted allocation** (Now, KRAKEN, code): Paper-only risk module exercising existing sizing tests.
- **Add maximum drawdown and Calmar ratio to paper fitness reports** (Now, KRAKEN, code): Extends existing Sharpe/Sortino calculations.
- **Paper backtest of funding-rate aware entry timing on perpetuals** (Now, KRAKEN, test): Uses simulated historical funding series only.
- **Implement volume-weighted average price deviation indicator for paper krakenbot** (Now, KRAKEN, code): New technical feature for evolve population.
- **Study of intraday seasonality patterns across 2025-2026 BTC data** (Now, KRAKEN, doc): Paper-only statistical report.
- **Add pairwise correlation decay filter to paper strategy selection** (Now, KRAKEN, code): Improves walk-forward candidate pruning.
- **Paper-only Monte-Carlo stress test harness for krakenbot risk module** (Now, KRAKEN, test): Generates synthetic paths from historical statistics.
- **Introduce partial profit scaling rules to paper trailing-stop simulator** (Now, KRAKEN, code): Extends ATR stop logic already present.
- **Historical study of liquidation cascade frequency on major pairs** (Now, KRAKEN, doc): Analysis limited to public exchange data.
- **Fitness function ablation study across 50 paper-evolve runs** (Now, KRAKEN, test): Quantifies weighting impact on strategy quality.
- **Add session-based volume profile indicator stub for paper krakenbot** (Now, KRAKEN, code): Paper-only addition to indicator library.
- **Implement fixed-point matrix multiply with dimensional units in SEAL** (Now, ENGRES, code): Exercises numerics and units features for engineering apps.
- **Add vector norm and cross-product module to SEAL linalg exercising units** (Now, ENGRES, code): Builds on prior matrix work; names exercised language features.
- **Draft simulation stepper API spec for Skynet with event scheduling** (Now, ENGRES, doc): Supports future physics/EDA engineering applications.
- **Implement basic HDL netlist emitter stub in AI lang for testnet** (Next, ENGRES, code): Language capability for hardware-interfacing research.
- **Write dataset loader and experiment harness in SEAL for STEM kit** (Now, ENGRES, code): Application that files gap reports on missing numerics.
- **Add linear solver stub with unit checking to SEAL stdlib** (Next, ENGRES, code): Enables engineering simulation apps.
- **Extend Skynet kernel with simple ODE integrator example** (Later, ENGRES, code): Demonstrates simulation stepping language feature.
- **Write minimal test vectors for SEAL dimensional type checker** (Now, LANG, test): Supports ENGRES numerics work.
- **Add LSP completion provider skeleton for Skynet types** (Next, LANG, toolchain): Follows existing LSP stub pattern.
- **Draft units extension design note for AI lang type system** (Now, LANG, doc): Research doc feeding ENGRES capabilities.
- **Add unit-test vectors for Skynet bytecode dispatch edge cases** (Now, M0, test): Matches current interpreter milestone order.
- **Document SEAL package manager integration points with journal** (Next, LANG, doc): Paper-safe language interface spec.
- **Write basic simulation scheduler load test in SEAL** (Later, ENGRES, test): Exercises engineering application patterns.

### 2026-W49
- **Implement volatility-targeted position sizing module for paper krakenbot** (Now, KRAKEN, code): Paper-only risk module using historical ATR, no live orders.
- **Add multi-timeframe regime filter using Hurst exponent to paper evolve** (Now, KRAKEN, code): Paper-only backtest filter exercising walk-forward windows.
- **Generate 2026-Q4 BTC funding-rate correlation study for paper krakenbot** (Now, KRAKEN, doc): Paper-only historical analysis report, no trading.
- **Extend paper krakenbot fitness with maximum drawdown penalty term** (Now, KRAKEN, code): Paper-only adjustment to existing multi-objective fitness.
- **Implement pair-correlation heat-map generator for paper strategy selection** (Now, KRAKEN, toolchain): Paper-only reporting tool for evolve candidates.
- **Add session-based volume profile filter to paper krakenbot backtests** (Now, KRAKEN, code): Paper-only intraday filter using simulated tick data.
- **Write unit tests for paper krakenbot order-book slippage model** (Now, KRAKEN, test): Paper-only test harness matching existing risk module style.
- **Implement Calmar ratio and Omega ratio in paper evolve metrics** (Now, KRAKEN, code): Paper-only addition to Sharpe/Sortino evaluation.
- **Paper study of overnight gap statistics on BTC/USDT 2025-2026** (Now, KRAKEN, doc): Paper-only historical report for krakenbot strategy design.
- **Create walk-forward equity-curve comparison report generator for paper strategies** (Now, KRAKEN, toolchain): Paper-only PDF output tool using existing backtest harness.
- **Implement cointegration-based pairs filter for paper krakenbot evolve** (Now, KRAKEN, code): Paper-only statistical filter for candidate selection.
- **Add tail-risk stress-test scenarios to paper krakenbot risk module** (Now, KRAKEN, test): Paper-only Monte-Carlo style tests on historical data.
- **Implement dimensional numeric types with unit checking in SEAL linalg** (Now, ENGRES, code): Adds units to matrix ops; exercises new language capability.
- **Write simulation stepper with fixed-timestep integrator in Skynet** (Now, ENGRES, code): Basic physics stepper exercising Skynet numerics.
- **Add vectorized linear solver stub to SEAL exercising linalg module** (Now, ENGRES, code): Engineering app naming required linalg feature.
- **Draft HDL gate-level netlist emitter design for AI lang** (Next, ENGRES, doc): Research doc for future EDA tooling in CIOS languages.
- **Implement basic dataset loader and experiment tracker in SEAL** (Now, ENGRES, code): STEM research kit component naming dataset tooling feature.
- **Add test vectors for Skynet kernel syscall interface** (Now, M0, test): Host-testable unit matching existing boot memory map style.
- **Draft units-aware type checker specification for AI lang** (Next, LANG, doc): Research doc closing gap from prior ENGRES matrix work.
- **Implement basic matrix determinant test harness in SEAL** (Now, ENGRES, test): Exercises dimensional types already present in linalg.
- **Add LSP hover provider skeleton for Skynet language server** (Next, LANG, toolchain): Mid-size toolchain stub for existing LSP work.
- **Write simulation scheduler load test in Skynet** (Now, ENGRES, test): Paper-only scheduler test naming simulation feature.
- **Document interface between SEAL journal and Skynet kernel hooks** (Now, LANG, doc): Follows existing SEAL-Skynet integration style.
- **Add configurable numeric precision modes to SEAL stdlib** (Next, LANG, code): Language capability job unblocking future ENGRES numerics apps.

### 2026-W49
- **Implement volatility-targeted position sizing module for paper evolve** (Now, KRAKEN, code): paper-only risk module using historical ATR, no real orders
- **Paper study of BTC funding-rate impact on overnight gap statistics** (Now, KRAKEN, doc): historical analysis only, testnet-safe
- **Extend paper fitness with maximum drawdown and Calmar ratio** (Now, KRAKEN, code): additive to existing Sharpe/Sortino, paper evolve only
- **Walk-forward backtest of multi-timeframe EMA crossover on 2025-2026 data** (Now, KRAKEN, test): paper harness using existing rolling-window runner
- **History study of intraday volatility clustering around economic releases** (Now, KRAKEN, doc): paper-only research report
- **Add session-based time filter to paper krakenbot decision engine** (Now, KRAKEN, code): paper-only, no live execution
- **Generate synthetic walk-forward equity curves for fitness validation** (Now, KRAKEN, test): paper-only test vectors
- **Paper study of slippage impact on high-frequency strategy returns** (Now, KRAKEN, doc): historical simulation only
- **Extend paper risk module with Kelly-criterion approximation** (Now, KRAKEN, code): paper-only sizing helper
- **Add RSI divergence detector to paper krakenbot indicator set** (Now, KRAKEN, code): paper-only feature
- **Backtest summary report generator for multi-objective fitness runs** (Now, KRAKEN, toolchain): paper-only PDF output, additive to existing harness
- **Implement basic matrix determinant with dimensional units in SEAL** (Now, ENGRES, code): exercises numerics and units; names required language features
- **Add vector norm and dot-product primitives to Skynet linalg module** (Now, ENGRES, code): paper simulation use case, names dimensional analysis
- **Draft spec for simulation stepper API in SEAL exercising time-step units** (Now, ENGRES, doc): engineering research capability closure
- **Implement simple 2-body physics simulator in Skynet calling linalg** (Next, ENGRES, code): application written in CIOS language; files gap report for missing numerics
- **Add test vectors for dimensional-analysis type checker in AI lang** (Now, ENGRES, test): closes gap from prior matrix work
- **Extend SEAL stdlib with basic linear solver stub for simulation apps** (Later, ENGRES, code): names linalg and units requirements
- **Add unit-test harness for Skynet simulation scheduler edge cases** (Now, M0, test): paper-only, matches existing style
- **Write interface spec for SEAL journal hook with units logging** (Now, LANG, doc): additive to existing journal contract
- **Implement basic LSP completion stub for Skynet kernel symbols** (Next, LANG, toolchain): paper-only, remotes first
- **Add package checksum verifier to SEAL hosted package manager spec** (Later, LANG, doc): toolchain safety only
- **Extract boot-time memory map test vectors into host unit suite** (Now, M0, test): matches existing parser work
- **Draft design note for linear resource types in future CIOS contracts** (Later, FUTURE, doc): research-only, no implementation
- **Add configurable regime-gate parameter sweep to paper krakenbot** (Now, KRAKEN, code): paper-only extension of ADX/EMA filter
- **History study of 2026-Q2 volume spikes versus realized volatility** (Now, KRAKEN, doc): paper-only analysis
- **Implement multi-objective Pareto front logger for paper evolve runs** (Now, KRAKEN, code): paper-only fitness tooling, additive to weighting work

### 2026-W49
- **Implement stochastic oscillator crossover filter for paper strategy evolution** (Now, KRAKEN, code): paper-only fitness component using historical test vectors
- **Extend paper krakenbot risk module with maximum drawdown guard** (Now, KRAKEN, code): simulated percentage-based limit, no real orders
- **Paper study of BTC/USDT overnight gap clustering 2025-2026** (Now, KRAKEN, doc): historical analysis only, no execution
- **Add volume-weighted average price (VWAP) deviation metric to paper fitness** (Now, KRAKEN, code): backtest-only indicator addition
- **Implement multi-timeframe EMA alignment check in paper evolve** (Now, KRAKEN, code): walk-forward safe, paper data only
- **Generate paper krakenbot correlation heat-map report for top-10 pairs** (Now, KRAKEN, doc): static historical study output
- **Add position sizing Monte-Carlo simulator to paper risk harness** (Now, KRAKEN, test): synthetic paths only, no live accounts
- **Paper study of funding-rate impact on ETH perpetual basis 2026-Q2** (Now, KRAKEN, doc): offline dataset analysis
- **Introduce Calmar ratio to paper krakenbot multi-objective fitness** (Now, KRAKEN, code): extension of existing Sharpe/Sortino code
- **Build paper-only order-book imbalance feature extractor for evolve** (Now, KRAKEN, code): uses public historical snapshots
- **Add session-based volatility filter to paper krakenbot decision logic** (Now, KRAKEN, code): simulated regime gate
- **Paper krakenbot: backtest summary of 50 random-walk equity curves** (Now, KRAKEN, test): purely synthetic validation
- **Implement Ichimoku cloud components for paper indicator suite** (Now, KRAKEN, code): paper-only library addition
- **Implement matrix determinant and inverse in SEAL linalg exercising units** (Now, ENGRES, code): exercises dimensional types in SEAL
- **Add basic 1-D convolution primitive to Skynet numerics stdlib** (Now, ENGRES, code): paper simulation stepping support
- **Write SEAL-based 2-body orbital simulator naming linalg features used** (Now, ENGRES, code): application in CIOS language, files gap report
- **Draft units/dimensional analysis spec for AI lang numerics module** (Next, ENGRES, doc): research doc for future compiler work
- **Add HDL gate-level netlist emitter stub to AI lang** (Next, ENGRES, toolchain): EDA feature exercised by future simulator app
- **Implement simple PID controller simulator in SEAL naming simulation API** (Now, ENGRES, code): engineering application in CIOS language
- **Extend Skynet bytecode interpreter with basic floating-point opcodes** (Next, M0, code): continues existing interpreter work
- **Write minimal test vectors for SEAL package manager dependency resolver** (Now, LANG, test): matches existing test style
- **Add LSP completion provider skeleton for Recon language** (Later, LANG, toolchain): paper-only language tooling
- **Add linear-algebra stress test to Skynet simulation scheduler** (Next, ENGRES, test): exercises load guard on t3.micro
- **Write design note for future VFS layer in Skynet M3** (Later, M3, doc): research only, no code change
- **Implement basic vector norm test harness in SEAL** (Now, ENGRES, test): closes gap from prior matrix work

### 2026-W49
- **Add MACD crossover filter to paper krakenbot evolve** (Now, KRAKEN, code): Paper-only indicator addition for strategy filtering.
- **Implement VWAP-based entry simulator in paper krakenbot engine** (Now, KRAKEN, code): Paper-only volume-weighted execution logic.
- **Historical study of BTC funding-rate impact on overnight gaps** (Now, KRAKEN, doc): Paper-only analysis of 2026-Q3 data.
- **Add Kelly-criterion sizing variant to paper risk module** (Now, KRAKEN, code): Paper-only position sizing extension.
- **Multi-timeframe EMA slope confluence check for paper evolve** (Now, KRAKEN, code): Paper-only strategy filter using higher-timeframe confirmation.
- **Volume spike detector module for paper krakenbot fitness** (Now, KRAKEN, code): Paper-only indicator for evolve evaluation.
- **Walk-forward optimization of RSI threshold parameters (paper)** (Now, KRAKEN, test): Paper-only parameter sweep harness.
- **Correlation decay study across 4-hour vs daily BTC windows** (Now, KRAKEN, doc): Paper-only historical research report.
- **Add stochastic oscillator divergence scoring to paper fitness** (Now, KRAKEN, code): Paper-only evolve extension.
- **Paper-only backtest of volatility-targeted position sizing** (Now, KRAKEN, test): Risk-adjusted sizing under simulated conditions.
- **Implement OBV indicator and trend filter for paper krakenbot** (Now, KRAKEN, code): Paper-only on-balance volume logic.
- **Study of weekend gap frequency on major pairs (paper data)** (Now, KRAKEN, doc): Paper-only statistical summary.
- **Add drawdown-duration penalty term to paper evolve fitness** (Now, KRAKEN, code): Paper-only multi-objective adjustment.
- **Rolling beta calculation module for paper strategy reports** (Now, KRAKEN, code): Paper-only market-relative risk metric.
- **Implement fixed-point numeric module in Skynet for simulation** (Now, ENGRES, code): Numerics rigor capability exercised by future simulators.
- **Add dimensional-analysis types to SEAL stdlib** (Next, ENGRES, code): Units feature for engineering apps written in SEAL.
- **Build 1-D physics stepper example in AI lang exercising linalg** (Now, ENGRES, code): Simulation application naming required language features.
- **Draft matrix decomposition primitives spec for Skynet linalg** (Later, ENGRES, doc): Research slice closing gap reports from prior ENGRES jobs.
- **Add basic HDL gate primitives to SEAL for EDA tooling** (Next, ENGRES, code): Hardware-interfacing capability in CIOS language.
- **Write dataset loader stub for experiment tooling in Skynet** (Now, ENGRES, code): Research tooling application naming dataset features.
- **Implement simple linear solver test harness in SEAL** (Next, ENGRES, test): Numerics application closing linalg gap reports.
- **Add LSP hover docs for Skynet numeric literals** (Later, LANG, toolchain): Language server improvement for engineering use.
- **Write unit-test vectors for SEAL package manager edge cases** (Now, LANG, test): Existing language work follow-up.
- **Extract boot-time memory map validator into host unit test** (Next, M0, code): OS milestone support.
- **Document SEAL journal hook contract for CIOS logging** (Now, LANG, doc): Language integration research slice.
- **Add scheduler load metric stub to Skynet kernel** (Later, M2, code): SMP milestone preparation.
- **Implement basic vector norm test in Skynet linalg module** (Now, ENGRES, test): Engineering application exercising numerics.

### 2026-W49
- **Implement Monte Carlo scenario generator for paper strategy robustness testing** (Now, KRAKEN, code): Pure simulation on historical paper data only.
- **Add maximum drawdown penalty term to paper evolve fitness function** (Now, KRAKEN, code): Extends existing multi-objective fitness, paper-only.
- **Paper study of overnight gap statistics on additional Kraken pairs** (Now, KRAKEN, doc): Historical analysis report, no execution.
- **Add correlation decay filter to paper evolve candidate pruning** (Now, KRAKEN, code): Improves existing pair filter logic.
- **Generate walk-forward equity curve comparison report for top paper strategies** (Now, KRAKEN, doc): Automated PDF output from existing harness.
- **Implement RSI divergence detector for paper strategy signals** (Now, KRAKEN, code): New indicator feature for evolve pipeline.
- **Study of regime persistence using hidden Markov models on paper BTC data** (Now, KRAKEN, doc): Research report only.
- **Add position sizing grid search to paper risk module tests** (Now, KRAKEN, test): Extends existing risk test suite.
- **Implement Kalman filter smoother for paper price series denoising** (Now, KRAKEN, code): Paper-only signal processing addition.
- **Historical study of flash-crash recovery times on Kraken feeds** (Now, KRAKEN, doc): Analysis of past events, no trading.
- **Add multi-timeframe EMA alignment check to paper evolve rules** (Now, KRAKEN, code): Strategy filter extension.
- **Paper-only backtest of volatility targeting overlay on existing strategies** (Now, KRAKEN, test): Simulation harness addition.
- **Implement dimensional analysis and unit checker in Skynet numerics stdlib (ENGRES)** (Now, ENGRES, code): Core language capability for engineering apps, paper only.
- **Write linear algebra matrix solver example in SEAL exercising new numerics (ENGRES)** (Now, ENGRES, code): Application names the units and linalg features used.
- **Draft spec for simulation stepper API in Skynet (ENGRES)** (Now, ENGRES, doc): Defines stepping primitives for future simulators.
- **Add basic HDL gate primitives to AI lang stdlib (ENGRES)** (Next, ENGRES, code): Language feature for EDA tooling, testnet safe.
- **Implement simple circuit simulator in SEAL calling new HDL primitives (ENGRES)** (Next, ENGRES, code): Engineering app that files gap reports for missing features.
- **Write dataset loader and experiment harness stub for Skynet (ENGRES)** (Now, ENGRES, toolchain): Research tooling primitive.
- **Add test vectors for Skynet bytecode interpreter edge cases** (Now, M0, test_vectors): Extends existing interpreter work.
- **Document SEAL package manager interface for future LSP integration** (Next, LANG, doc): Follows existing package manager stub.
- **Add minimal units test harness for Skynet numerics (ENGRES)** (Now, ENGRES, test): Validates dimensional analysis feature.
- **Write design note on hardware register access primitives for future drivers** (Later, M3, doc): OS milestone planning only.
- **Extend Recon test runner with language feature coverage metrics** (Next, LANG, toolchain): Improves existing integration.
- **Prototype basic matrix multiplication kernel in SEAL (ENGRES)** (Now, ENGRES, code): Exercises linalg capability for simulators.
- **Add static analysis rule for unused imports in AI lang compiler** (Later, LANG, toolchain): Follows existing compiler work.

### 2026-W49
- **Implement RSI divergence filter in paper-evolve fitness** (Now, KRAKEN, code): paper-only strategy evolution improvement.
- **Paper study of volume-volatility correlation on BTC/USDT** (Now, KRAKEN, doc): historical analysis using existing testnet data only.
- **Add maximum drawdown to paper krakenbot fitness metrics** (Now, KRAKEN, code): extends risk reporting in paper backtests.
- **Simulate order slippage model for paper krakenbot engine** (Now, KRAKEN, code): paper-only execution realism, no real orders.
- **Walk-forward study of overnight gap risk on paper strategies** (Now, KRAKEN, doc): historical paper analysis only.
- **Add On-Balance Volume indicator to paper krakenbot** (Now, KRAKEN, code): paper-only technical indicator.
- **Paper backtest of mean-reversion vs trend-following regimes** (Now, KRAKEN, test): uses existing walk-forward harness on paper data.
- **Extend paper fitness with Calmar ratio** (Now, KRAKEN, code): paper-only performance metric addition.
- **Historical study of funding rate impact on paper positions** (Now, KRAKEN, doc): analysis limited to public testnet history.
- **Add Ichimoku cloud to paper indicator set** (Now, KRAKEN, code): paper-only extension.
- **Unit tests for paper slippage and fee models** (Now, KRAKEN, test): validates existing paper engine modules.
- **Implement basic matrix multiply in Skynet for linalg primitives** (Now, ENGRES, code): exercises numerics capability, names linalg feature exercised.
- **Add simple unit/dimensional types to AI lang stdlib** (Now, ENGRES, code): part A of numerics rigor; writes gap report for missing ops.
- **Draft simulation stepping API spec for SEAL** (Now, ENGRES, doc): engineering research doc naming simulation feature.
- **Implement HDL gate primitives extension in AI lang (part B)** (Next, ENGRES, code): follows finished #2054; names EDA feature exercised.
- **Write toy linear-algebra solver in Skynet exercising new matrix ops** (Next, ENGRES, code): application naming linalg capability; files gap report.
- **Add basic dataset loader stub to Recon for experiment tooling** (Now, ENGRES, toolchain): research tooling in CIOS language.
- **Document numeric precision contract for Skynet kernel** (Now, LANG, doc): supports ENGRES numerics work.
- **Write minimal units-aware calculator example in SEAL** (Next, ENGRES, code): application naming dimensional analysis feature.
- **Draft HDL netlist export stub for AI lang EDA tooling** (Later, ENGRES, doc): part A of hardware interfacing research.
- **Integrate basic linalg test vectors into Skynet CI sweep** (Next, LANG, test): validates new matrix primitives.
- **Add package-level test for SEAL simulation step primitive** (Later, LANG, test): follows simulation spec.
- **Propose minimal VFS extension for journaled engineering logs** (Later, M4, doc): OS doc supporting research tooling.
- **Sketch hardware-interfacing syscall stub in Skynet for EDA** (Later, ENGRES, code): part B after netlist doc; names HDL feature.

### 2026-W49
- **Paper Kraken: Implement volume-weighted average price filter in backtest engine** (Now, KRAKEN, code): paper-only risk filter addition
- **Paper Kraken: Extend walk-forward to include multi-timeframe regime labels** (Now, KRAKEN, test): paper-only cross-validation enhancement
- **Paper Kraken: History study of 2025-Q4 BTC order-book imbalance patterns** (Now, KRAKEN, doc): paper-only historical analysis
- **Paper Kraken: Add maximum drawdown duration metric to evolve reports** (Now, KRAKEN, code): paper-only fitness metric
- **Paper Kraken: Implement correlation-breakdown detector for pair selection** (Now, KRAKEN, code): paper-only strategy filter
- **Paper Kraken: Add RSI divergence scanner to indicator library** (Now, KRAKEN, code): paper-only indicator extension
- **Paper Kraken: Fitness weighting study for Calmar vs Omega ratio balance** (Now, KRAKEN, doc): paper-only multi-objective analysis
- **Paper Kraken: Simulate funding-rate impact on intraday strategy returns** (Now, KRAKEN, code): paper-only backtest extension
- **Paper Kraken: Add session-volume profile breakout filter** (Now, KRAKEN, code): paper-only indicator
- **Paper Kraken: Implement walk-forward with expanding window option** (Now, KRAKEN, test): paper-only validation runner
- **Paper Kraken: History study of ETH/BTC basis convergence events** (Now, KRAKEN, doc): paper-only historical report
- **Paper Kraken: Add tail-risk metric (CVaR) to evolve fitness** (Now, KRAKEN, code): paper-only risk metric
- **ENGRES: Implement units-aware numeric solver in SEAL exercising dimensional analysis** (Now, ENGRES, code): engineering app naming linalg and units features, files gap report
- **ENGRES: Build simulation stepper test harness in Skynet with time-unit checks** (Now, ENGRES, test): engineering application exercising simulation stepping
- **ENGRES: Add matrix decomposition stub in AI lang with type-checked units** (Now, ENGRES, code): engineering app naming numerics and type rigor
- **ENGRES: Draft HDL gate-level simulator skeleton in SEAL** (Next, ENGRES, code): engineering application exercising HDL features
- **ENGRES: Write dataset loader with experiment metadata in Skynet** (Now, ENGRES, code): research tooling app naming dataset features
- **ENGRES: Implement basic linear-algebra benchmark in SEAL reporting gaps** (Now, ENGRES, test): engineering app exercising linalg module
- **Skynet: Add syscall stub for journaled memory allocation** (Next, M1, code): OS milestone extension
- **SEAL: Extend stdlib with vectorized math primitives** (Now, LANG, code): language capability for numerics
- **AI lang: Add type-checker test vectors for resource-linear types** (Next, LANG, test): language feature test
- **Toolchain: Add allowed Rust 1.82 formatter via cios-toolchain** (Now, TOOLCHAIN, toolchain): install from allowlist only
- **Recon: Add unit-test skeleton for kernel hook interface** (Later, LANG, test): language test harness
- **ENGRES: Write STEM calculator exercising units and simulation in Skynet** (Next, ENGRES, code): engineering application naming units and stepping
- **AI lang: Extend compiler with basic linalg type inference** (Later, LANG, code): language capability for numerics

### 2026-W49
- **Implement stochastic oscillator %K/%D in paper-evolve strategy module** (Now, KRAKEN, code): paper-only addition for backtest and walk-forward use
- **Extend paper krakenbot risk module with max-drawdown circuit breaker** (Now, KRAKEN, code): paper-only simulation of position exit rules
- **Paper study of BTC/USDT overnight gap frequency 2024-2026** (Now, KRAKEN, doc): historical analysis feeding future fitness weights
- **Paper-only study of RSI divergence patterns on ETH/USDT** (Now, KRAKEN, doc): history study to inform next fitness weighting
- **Implement position sizing by volatility targeting in paper krakenbot** (Now, KRAKEN, code): paper-only extension of existing risk module
- **Add On-Balance Volume (OBV) indicator stub to paper evolve** (Now, KRAKEN, code): paper-only indicator for candidate strategy testing
- **Walk-forward backtest of dual-EMA + volume filter on 2025 data slice** (Now, KRAKEN, test): paper-only validation run using existing harness
- **Paper krakenbot fitness: add Calmar ratio term to multi-objective score** (Now, KRAKEN, code): paper-only update to evolve objective
- **Generate paper-only equity curve statistics report for top 50 evolved strategies** (Now, KRAKEN, toolchain): automated PDF summary using existing backtest output
- **Paper study of funding-rate impact on perpetual-swap strategy returns** (Now, KRAKEN, doc): historical analysis safe for evolve parameter tuning
- **Add Ichimoku cloud components to paper krakenbot indicator set** (Now, KRAKEN, code): paper-only library addition for regime detection
- **Implement linear-algebra matrix multiply primitive in Skynet stdlib** (Now, ENGRES, code): numerics capability exercised by future simulation apps
- **Write units/dimensional-analysis checker prototype in SEAL** (Now, ENGRES, code): language feature for engineering calculators and simulators
- **Build simple 1-D physics stepper example in AI lang exercising numeric rigor** (Now, ENGRES, code): engineering application naming required language features
- **Draft spec for simulation time-step scheduler in Skynet** (Now, ENGRES, doc): capability needed by future STEM research kit
- **Add basic vector dot-product and norm ops to SEAL stdlib** (Now, ENGRES, code): linalg primitive for engineering applications
- **Write HDL gate-level netlist emitter stub in AI lang** (Next, ENGRES, code): EDA feature exercised by future hardware-interfacing tools
- **Document interface between Skynet journal and SEAL logging for engineering apps** (Now, LANG, doc): closes gap reported by planned simulation work
- **Add test-vector suite for Skynet bytecode numeric instructions** (Now, M0, test): supports early milestone before larger interpreter work
- **Implement basic matrix determinant helper in SEAL for linalg roadmap** (Next, ENGRES, code): language capability exercised by future engineering apps
- **Write design note for dataset loader primitive in Skynet** (Later, ENGRES, doc): experiment tooling needed by research kit
- **Add floating-point comparison tolerance helper to SEAL stdlib** (Now, LANG, code): numerics support for engineering applications
- **Sketch VFS inode stub interface for M3 milestone** (Later, M3, doc): OS milestone prep after current M0/M1 items
- **Propose package layout for future CIOS research-kit crate** (Next, ENGRES, doc): engineering application scaffolding

### 2026-W49
- **Add MACD indicator library to paper krakenbot evolve** (Now, KRAKEN, code): Paper-only indicator addition for fitness evaluation.
- **Implement stochastic RSI variant in paper evolve fitness** (Now, KRAKEN, code): Paper-only extension of existing oscillator work.
- **Paper study of 2026-Q4 altcoin correlation decay** (Now, KRAKEN, doc): Historical analysis safe for paper krakenbot.
- **Add funding-rate adjusted Sharpe to paper reports** (Now, KRAKEN, code): Paper-only risk metric extension.
- **Walk-forward backtest with regime-switching windows** (Now, KRAKEN, test): Paper-only enhancement to existing harness.
- **Fitness penalty for overnight gap risk in paper evolve** (Now, KRAKEN, code): Paper-only multi-objective weighting addition.
- **Historical study of 2026 flash-crash patterns on Kraken pairs** (Now, KRAKEN, doc): Paper-only volatility clustering report.
- **Add VWAP deviation filter to paper position sizing** (Now, KRAKEN, code): Paper-only risk module improvement.
- **Multi-timeframe EMA crossover backtest runner (paper)** (Now, KRAKEN, test): Paper-only walk-forward extension.
- **Implement Ichimoku cloud signals in paper indicator lib** (Now, KRAKEN, code): Paper-only addition to existing indicators.
- **Paper study of leverage decay under simulated funding** (Now, KRAKEN, doc): Historical analysis for krakenbot risk.
- **Unit tests for paper slippage model under volume spikes** (Now, KRAKEN, test): Paper-only test coverage for risk module.
- **Optimize evolve population diversity via entropy metric (paper)** (Now, KRAKEN, code): Paper-only fitness function refinement.
- **Implement units/dimensional analysis primitives in Skynet numerics** (Now, ENGRES, code): Language capability for engineering simulation apps.
- **Add basic linear algebra solver to SEAL stdlib (ENGRES matrix app)** (Now, ENGRES, code): Exercises linalg feature; names gap report from prior ODE work.
- **Draft spec for HDL gate primitives in AI lang (testnet only)** (Next, ENGRES, doc): Engineering research capability for EDA tooling.
- **Write simulation stepper with fixed-step integrator in Skynet** (Now, ENGRES, code): Application exercising numerics; files gap report.
- **Implement simple circuit netlist parser in AI lang** (Later, ENGRES, code): EDA feature exercise; paper/testnet only.
- **Write design doc for dimensional units in contract types** (Next, LANG, doc): Language research for numerics rigor.
- **Add LSP hover docs stub for Skynet kernel syscalls** (Now, LANG, toolchain): Tooling follow-on to existing LSP work.
- **Unit tests for AI lang type checker on testnet vesting templates** (Now, SC, test): Testnet-only SC verification chain.
- **Extract boot VFS stub into host-testable module (M0)** (Next, M0, code): OS milestone progression, paper only.
- **Add matrix transpose primitive to Skynet for simulation apps** (Now, ENGRES, code): Capability closure from prior gap report.
- **Sketch scheduler SMP hook design for M2 milestone** (Later, M2, doc): OS research slice, no implementation.

### 2026-W49
- **Implement stochastic oscillator backtest variant for paper evolve** (Now, KRAKEN, code): walk-forward safe addition to fitness evaluation.
- **Extend paper position sizing with volatility-adjusted Kelly criterion** (Now, KRAKEN, code): simulation-only risk module update.
- **Add multi-timeframe EMA crossover filter to paper strategy evolve** (Now, KRAKEN, code): improves existing regime detection without live orders.
- **Write unit tests for paper Krakenbot maximum drawdown guard** (Now, KRAKEN, test): harness matches current risk module style.
- **Implement RSI divergence detector for paper backtest reports** (Now, KRAKEN, code): fitness function helper, paper data only.
- **Generate synthetic volatility surface dataset for paper evolve training** (Now, KRAKEN, code): offline generator feeding walk-forward loops.
- **Paper history study of ETH/BTC basis convergence 2026-Q2** (Now, KRAKEN, doc): analysis using archived public feeds.
- **Implement volume-weighted average price simulator in paper engine** (Now, KRAKEN, code): backtest-only execution model addition.
- **Add Pareto-front multi-objective fitness logging to paper evolve** (Now, KRAKEN, code): chained follow-on to existing weighting work.
- **Write paper-only Monte-Carlo scenario generator for strategy stress** (Now, KRAKEN, toolchain): feeds existing walk-forward harness.
- **Extend paper Krakenbot with session-based gap risk filter** (Now, KRAKEN, code): indicator-style addition for evolve candidates.
- **Implement basic numerics matrix multiply primitive in SEAL stdlib** (Now, ENGRES, code): exercises new linalg capability for simulation apps.
- **Write 2D heat diffusion simulator in Skynet calling linalg module** (Now, ENGRES, code): names dimensional-analysis and stepping features used.
- **Add unit-aware floating point type to AI lang stdlib** (Now, ENGRES, code): supports future engineering calculator apps.
- **Draft spec for SEAL HDL netlist export to EDA tool** (Next, ENGRES, doc): closes gap from recent circuit simulator work.
- **Implement simple RC circuit analyzer in SEAL using new HDL gates** (Now, ENGRES, code): application naming the primitives exercised.
- **Add test vectors for Skynet simulation timestep accuracy** (Now, ENGRES, test): validates stepping under load guard.
- **Write minimal VFS inode stub in Skynet kernel source** (Next, M3, code): early OS milestone, host-testable only.
- **Document SEAL package checksum integration with journal hook** (Now, LANG, doc): follows existing logging contract pattern.
- **Add LSP hover provider skeleton for AI lang types** (Next, LANG, toolchain): extends prior LSP stubs without repo creation.
- **Add basic experiment dataset loader helper to Recon test harness** (Now, LANG, code): supports ENGRES tooling without Drive overwrite.
- **Implement linear solver stress test in Skynet calling new matrix ops** (Next, ENGRES, test): chained from matrix primitive, names features used.
- **Draft minimal testnet multisig contract template in AI lang** (Next, SC, smart-contract): local VM verification only.

### 2026-W49
- **Implement stochastic oscillator in paper evolve pipeline** (Now, KRAKEN, code): Paper-only backtest-safe indicator extension.
- **Add volume profile analysis module for paper krakenbot** (Now, KRAKEN, code): Paper-only historical study helper.
- **Extend paper fitness with maximum drawdown penalty** (Now, KRAKEN, code): Paper-only risk metric for evolve.
- **Paper study of BTC/USDT autocorrelation lags 2026-Q2** (Now, KRAKEN, doc): Paper-only historical volatility research.
- **Implement RSI divergence detector for paper strategy evolve** (Now, KRAKEN, code): Paper-only signal filter addition.
- **Write unit tests for paper position sizing under volatility scaling** (Now, KRAKEN, test): Paper-only risk harness.
- **Add Fibonacci retracement levels to paper krakenbot indicators** (Now, KRAKEN, code): Paper-only technical study tool.
- **Paper backtest of mean-reversion on ETH/USDT with walk-forward** (Now, KRAKEN, test): Paper-only strategy validation.
- **Extend paper evolve with turnover cost model** (Now, KRAKEN, code): Paper-only transaction friction simulation.
- **Historical study of funding rate impact on paper perpetuals** (Now, KRAKEN, doc): Paper-only market microstructure report.
- **Add Kalman filter smoother stub to paper krakenbot signals** (Now, KRAKEN, code): Paper-only noise reduction experiment.
- **Paper-only multi-objective Pareto front visualizer for evolve** (Now, KRAKEN, toolchain): Paper-only reporting extension.
- **Implement dimensional units checker in Skynet numerics stdlib (ENGRES)** (Now, ENGRES, code): Language capability for engineering apps, paper only.
- **Add basic matrix multiply example in SEAL for linear solver app (ENGRES)** (Now, ENGRES, code): Engineering application exercising linalg feature.
- **Draft spec for simulation stepper in Skynet with ODE hooks (ENGRES)** (Now, ENGRES, doc): Capability gap closure for STEM simulators.
- **Write HDL stub generator in AI lang for testnet EDA tool (ENGRES)** (Next, ENGRES, code): Engineering app naming HDL feature exercised.
- **Add dataset loader helper to SEAL stdlib for experiment tooling (ENGRES)** (Now, ENGRES, code): Research kit primitive, paper only.
- **Implement simple circuit simulator skeleton in Skynet (ENGRES)** (Later, ENGRES, code): Hardware interfacing app in CIOS language.
- **Extend AI lang Solidity generator with basic vesting schedule** (Next, SC, code): Testnet-only smart-contract template.
- **Write minimal VFS read test for Skynet M0** (Now, M0, test): Early OS milestone verification.
- **Draft numerics rigor spec for CIOS engineering apps (ENGRES)** (Now, ENGRES, doc): Capability definition for STEM research kit.
- **Implement basic linalg type inference test in AI lang** (Next, LANG, test): Language feature test, paper safe.

### 2026-W49
- **Implement RSI divergence detector in paper-evolve** (Now, KRAKEN, code): paper-only strategy filter using existing price data
- **Add volatility targeting module to paper risk simulator** (Now, KRAKEN, code): paper-only position sizing under vol constraints
- **Paper study of BTC/USDT correlation with ETH over 2025-2026** (Now, KRAKEN, doc): historical analysis for krakenbot strategy design
- **Build walk-forward regime-split backtest report generator** (Now, KRAKEN, toolchain): paper-only PDF output from existing harness
- **Add ADX threshold filter to paper krakenbot entry rules** (Now, KRAKEN, code): indicator extension for evolve candidates
- **Paper history study of overnight gap patterns on Kraken pairs** (Now, KRAKEN, doc): volatility clustering research for risk module
- **Add Calmar ratio to paper-evolve fitness evaluation** (Now, KRAKEN, code): new performance metric for strategy ranking
- **Paper backtest of mean-reversion filter on 2026-Q2 data** (Now, KRAKEN, test): walk-forward validation of existing indicator set
- **Generate synthetic price series generator for krakenbot tests** (Now, KRAKEN, toolchain): paper-only data augmentation tool for evolve
- **Add session-based volume profile indicator stub** (Now, KRAKEN, code): paper-only intraday pattern detection
- **Implement basic numerics module with fixed-point arithmetic in Skynet** (Now, ENGRES, code): language capability for engineering simulators
- **Write dimensional analysis checker stub for Skynet type system** (Now, ENGRES, code): units support exercised by future STEM calculator app
- **Build simple ODE stepper example app in SEAL exercising linalg** (Now, ENGRES, code): simulation stepping feature named in gap report
- **Draft HDL gate-level netlist emitter for AI lang testnet SC** (Next, ENGRES, code): EDA tooling capability in CIOS language
- **Add matrix multiply primitive to Skynet stdlib with test vectors** (Now, LANG, code): numerics foundation for ENGRES apps
- **Write unit tests for SEAL package loader edge cases** (Now, LANG, test): host-testable harness matching existing style
- **Document Skynet kernel syscall table for M0 milestone** (Now, M0, doc): paper reference for boot memory map work
- **Implement basic linear solver example in Skynet for ENGRES** (Next, ENGRES, code): linalg feature exercised by research kit app
- **Extend Recon syntax test vectors for new LSP keywords** (Next, LANG, test): incremental addition to existing stub
- **Draft spec for simulation timestep API in SEAL** (Later, ENGRES, doc): capability gap closure for future engineering apps
- **Add checksum-verified dnf package install job for tree-sitter** (Now, TOOLCHAIN, toolchain): allowed-list only, under disk budget
- **Write minimal VFS read test for Skynet M3 milestone** (Next, M3, test): matches prior VFS stub work
- **Implement dataset loader stub in Skynet for experiment tooling** (Later, ENGRES, code): research tooling feature named by STEM kit app

### 2026-W49
- **Add MACD histogram crossover filter to paper-evolve strategy library** (Now, KRAKEN, code): paper-only indicator extension for krakenbot evolve
- **Implement volume-weighted average price (VWAP) simulator in paper krakenbot** (Now, KRAKEN, code): paper-only backtest module, no live data
- **Add stochastic oscillator to paper indicator suite with walk-forward test** (Now, KRAKEN, test): paper-only validation harness
- **Implement position sizing grid search for paper risk parity** (Now, KRAKEN, code): paper-only parameter sweep in evolve
- **History study of correlation decay between altcoin pairs** (Now, KRAKEN, doc): paper-only statistical report
- **Add Kalman filter smoother stub to paper-evolve signal processing** (Now, KRAKEN, code): paper-only optional module
- **Paper backtest of mean-reversion pairs on ETH/BTC** (Now, KRAKEN, test): walk-forward only, no execution
- **Refine evolve mutation rate schedule using paper volatility regimes** (Now, KRAKEN, code): paper-only adaptive fitness
- **Generate paper equity curve comparison report for 10 strategies** (Now, KRAKEN, doc): automated PDF output only
- **Add On-Balance Volume (OBV) indicator to paper krakenbot** (Now, KRAKEN, code): paper-only library addition
- **Unit tests for paper slippage model under varying liquidity** (Now, KRAKEN, test): simulated only
- **Paper study of fat-tail events in 2026-Q2 crypto returns** (Now, KRAKEN, doc): historical analysis only
- **Write linear solver example app in SEAL exercising linalg feature** (Now, ENGRES, code): names required language capability, files gap report
- **Draft spec for simulation stepper primitive in AI lang** (Now, ENGRES, doc): supports future ODE/HDL engineering apps
- **Add test vectors for fixed-point arithmetic in Skynet stdlib** (Now, LANG, test): supports numerics rigor roadmap
- **Implement simple circuit netlist parser stub in Recon** (Next, ENGRES, code): EDA tooling exercise, paper only
- **Write design note for dataset loader primitive in SEAL** (Now, ENGRES, doc): experiment tooling for research kit
- **Add basic ODE integrator test harness to Skynet kernel** (Next, LANG, test): unblocks simulation stepping apps
- **Draft minimal HDL gate primitive spec for AI lang** (Later, ENGRES, doc): future hardware interfacing capability
- **Implement unit-aware calculator example in SEAL** (Now, ENGRES, code): names dimensional analysis feature exercised
- **Add LSP hover doc support stub for Skynet types** (Next, LANG, toolchain): improves engineering app development
- **Extract journal hook example into SEAL stdlib test** (Now, LANG, test): follows existing kernel stub pattern
- **Document numerics precision contract for CIOS engineering apps** (Now, ENGRES, doc): closes gap from prior linear solver work
- **Add basic VFS read test vector for M3 milestone** (Later, M3, test): follows existing memory map work

### 2026-W49
- **Implement Calmar ratio in paper-evolve fitness metrics** (Now, KRAKEN, code): Paper-only backtest metric addition.
- **Paper study of 2025-2026 BTC intraday seasonality patterns** (Now, KRAKEN, doc): Historical analysis only, no execution.
- **Add stochastic oscillator crossover filter to paper evolve** (Now, KRAKEN, code): Paper-only strategy component.
- **Monte Carlo path sampling for paper strategy robustness testing** (Now, KRAKEN, test): Simulated paths only; testnet safe.
- **Extend paper krakenbot with volume-weighted average price tracker** (Now, KRAKEN, code): Paper-only indicator.
- **Add profit-factor and expectancy metrics to paper fitness evaluation** (Now, KRAKEN, code): Paper-only extension.
- **Paper history study of funding rate impact on perpetual strategies** (Now, KRAKEN, doc): Analysis of public records only.
- **Implement Kelly criterion approximation in paper position sizing module** (Now, KRAKEN, code): Paper-only risk calculation.
- **Add ADX slope change detector to regime filter in paper evolve** (Now, KRAKEN, code): Paper-only enhancement.
- **Generate synthetic price series for paper backtest stress testing** (Now, KRAKEN, test): Generated data only.
- **Multi-timeframe EMA alignment check for paper strategy signals** (Now, KRAKEN, code): Paper-only filter logic.
- **Paper report on maximum adverse excursion distributions** (Now, KRAKEN, doc): Historical simulation study.
- **Implement basic units and dimensional analysis types in Skynet stdlib** (Now, ENGRES, code): Language capability for engineering apps; paper only.
- **Write linear algebra matrix multiply example in SEAL exercising new types** (Now, ENGRES, code): Exercises linalg feature; no external deps.
- **Draft spec for simulation stepping primitives in AI lang** (Now, ENGRES, doc): Supports future STEM simulators.
- **Add simple ODE solver stub to Skynet for physics simulation apps** (Next, ENGRES, code): Part A of chained simulator work; names numerics feature.
- **Implement dataset loader helper in Recon for experiment tooling** (Now, ENGRES, toolchain): Supports engineering research datasets.
- **Write HDL register map generator example in AI lang** (Later, ENGRES, code): Exercises EDA feature; testnet only.
- **Implement basic numerics rigour test harness for Skynet** (Now, ENGRES, test): Closes gap from linear solver app.
- **Extend AI lang compiler with simple dimensional type checker stub** (Next, LANG, code): Supports units feature for ENGRES apps.
- **Write calculator example in SEAL using new linalg primitives** (Now, ENGRES, code): Engineering app naming exercised features.
- **Add static analysis pass skeleton for Recon language** (Later, LANG, toolchain): Paper-only; follows existing syntax tests.
- **Draft hardware register map spec update for Skynet M1** (Next, M1, doc): Follows existing register map reader.

### 2026-W49
- **Implement stochastic oscillator for paper strategy backtests** (Now, KRAKEN, code): Paper-only indicator addition for evolve fitness.
- **Extend paper krakenbot risk module with max-drawdown guard** (Now, KRAKEN, code): Paper-only risk rule for walk-forward evaluation.
- **Paper study of 2025 BTC funding-rate regimes** (Now, KRAKEN, doc): Historical analysis safe for paper krakenbot.
- **Add multi-timeframe EMA filter to paper evolve** (Now, KRAKEN, code): Paper-only strategy filter improvement.
- **Fitness weighting study for volatility-adjusted returns (paper)** (Now, KRAKEN, doc): Research slice for paper krakenbot fitness.
- **Implement volume-profile indicator stub for paper backtests** (Now, KRAKEN, code): Paper-only indicator for krakenbot engine.
- **Paper krakenbot: unit tests for position sizing under volatility** (Now, KRAKEN, test): Paper-only test coverage for risk module.
- **History study of ETH/USDT intraday momentum clusters (paper)** (Now, KRAKEN, doc): Safe historical research for krakenbot.
- **Add Fibonacci retracement simulator to paper evolve** (Now, KRAKEN, code): Paper-only technical module for strategy evaluation.
- **Walk-forward robustness test for existing paper strategies** (Now, KRAKEN, test): Paper-only extension of backtest harness.
- **Add OBV indicator to paper krakenbot indicator set** (Now, KRAKEN, code): Paper-only volume indicator for evolve.
- **Paper study of slippage impact on high-frequency signals** (Now, KRAKEN, doc): Historical analysis safe for krakenbot reports.
- **Multi-objective Pareto front visualizer for paper fitness** (Now, KRAKEN, toolchain): Paper-only reporting tool for evolve runs.
- **Implement units/dimensional analysis primitives in Skynet** (Now, ENGRES, code): Language capability for engineering numerics apps.
- **Build simple circuit simulator in AI lang exercising linalg** (Now, ENGRES, code): Engineering app naming linalg feature exercised.
- **Draft spec for HDL gate primitives in SEAL** (Next, ENGRES, doc): Language capability research for EDA tooling.
- **Add linear solver example app in Skynet for STEM kit** (Now, ENGRES, code): Engineering application filing gap report on numerics.
- **Write dataset loader stub for experiment tooling in Recon** (Next, ENGRES, code): Research tooling primitive in CIOS language.
- **Skynet: extend kernel with basic matrix multiply stub** (Now, LANG, code): Numerics support unblocking ENGRES apps.
- **SEAL: minimal package manifest format design note** (Next, LANG, doc): Language packaging research.
- **Document Skynet syscall interface for hardware registers** (Now, M0, doc): OS milestone doc slice.
- **Recon: syntax test vector generator for LSP** (Later, LANG, toolchain): Toolchain job for language server work.
- **AI lang: basic simulation stepper example in stdlib** (Next, ENGRES, code): Engineering app exercising stepping primitive.
- **Write gap report template for CIOS engineering apps** (Now, ENGRES, doc): Research tooling doc for ENGRES workflow.
- **Skynet M0: host-testable memory map unit test addition** (Next, M0, test): OS milestone test extension.
- **Draft minimal VFS read contract for future M3** (Later, M3, doc): OS design doc for later milestone.

### 2026-W49
- **Add MACD histogram crossover signals to paper krakenbot indicator set** (Now, KRAKEN, code): Paper-only extension to existing indicator library, no live data.
- **Implement multi-objective Pareto front selection in paper evolve** (Now, KRAKEN, code): Paper-only fitness improvement for strategy candidates.
- **Paper study of 2026-Q4 BTC funding rate regimes** (Now, KRAKEN, doc): Historical analysis using public test data only.
- **Add session-based volume profile simulator to paper krakenbot** (Now, KRAKEN, code): Paper-only backtest module for intraday patterns.
- **Extend paper evolve with transaction cost model variants** (Now, KRAKEN, test): Unit tests for simulated fee and slippage impact.
- **Generate synthetic mean-reversion datasets for paper strategy testing** (Now, KRAKEN, toolchain): Offline data generator for walk-forward validation.
- **Add Hurst exponent filter to paper krakenbot regime detection** (Now, KRAKEN, code): Paper-only enhancement to existing EMA/ADX logic.
- **Fitness weighting study for latency-sensitive paper strategies** (Now, KRAKEN, doc): Research note on multi-objective trade-offs.
- **Implement bootstrap confidence intervals for paper backtest metrics** (Now, KRAKEN, code): Statistical module for paper-only performance reports.
- **Add Ichimoku cloud components to paper indicator library** (Now, KRAKEN, code): Extension for existing technical analysis pipeline.
- **Paper analysis of volatility clustering persistence on ETH pairs** (Now, KRAKEN, doc): Study using archived public market data.
- **Risk-adjusted return surface explorer for paper evolve** (Now, KRAKEN, toolchain): Visualization tool for offline fitness landscapes.
- **Add order-book imbalance proxy to paper krakenbot simulator** (Now, KRAKEN, code): Synthetic depth model for backtesting only.
- **Unit tests for paper position sizing under varying leverage caps** (Now, KRAKEN, test): Isolated test suite matching existing risk module style.
- **Implement dense matrix multiplication primitive in Skynet** (Now, ENGRES, code): Numerics capability exercised by future simulation apps.
- **Add units and dimensional analysis types to SEAL stdlib** (Next, ENGRES, code): Language feature for engineering calculation safety.
- **Build 2D rigid-body physics stepper in AI lang** (Now, ENGRES, code): Simulator naming linalg and stepping primitives used.
- **Draft spec for linear algebra DSL subset in Skynet** (Now, ENGRES, doc): Research slice guiding later stdlib work.
- **Add basic ODE solver example to SEAL kernel hooks** (Next, ENGRES, code): Simulation stepping feature exercised by research apps.
- **Write HDL register generator stub in AI lang for testnet** (Later, ENGRES, toolchain): EDA tooling skeleton, paper/testnet only.
- **Implement vector norm and dot-product builtins in Skynet** (Now, ENGRES, code): Core numerics block for engineering applications.
- **Design doc for dataset versioning tool in CIOS languages** (Next, ENGRES, doc): Experiment tooling research note.
- **Extend Skynet LSP with basic symbol resolution for numerics** (Next, LANG, toolchain): Supports engineering code navigation.
- **Write minimal VFS read test vector set for M3** (Later, M3, test): Matches existing memory-map parser tests.
- **Document SEAL journal hook interaction with engineering loggers** (Now, LANG, doc): Interface contract for research apps.
- **Add package manifest validator for SEAL hosted mode** (Later, LANG, toolchain): Bootstrap for future package manager work.

### 2026-W49
- **Paper study of volume-volatility correlation on ETH/USDT history** (Now, KRAKEN, doc): paper-only historical analysis report
- **Implement Kelly-criterion position sizing in paper evolve** (Now, KRAKEN, code): paper-only risk module extension
- **Add RSI divergence detector to paper krakenbot indicators** (Now, KRAKEN, code): paper-only indicator for strategy evolution
- **Walk-forward backtest of multi-timeframe EMA crossover on paper data** (Now, KRAKEN, test): paper-only validation harness extension
- **Fitness weighting study for drawdown vs return in paper evolve** (Now, KRAKEN, doc): paper-only multi-objective analysis
- **Implement stochastic oscillator in paper krakenbot indicator set** (Now, KRAKEN, code): paper-only library addition
- **Paper history study of overnight gap patterns on BTC/USDT** (Now, KRAKEN, doc): paper-only volatility clustering report
- **Add maximum drawdown filter to paper evolve candidate pruning** (Now, KRAKEN, code): paper-only risk control in evolution loop
- **Implement Ichimoku cloud signals for paper krakenbot strategies** (Now, KRAKEN, code): paper-only indicator and backtest integration
- **Paper-only Monte-Carlo simulation of strategy robustness** (Now, KRAKEN, test): paper-only fitness robustness test
- **Add VWAP deviation metric to paper krakenbot reports** (Now, KRAKEN, code): paper-only reporting extension
- **History study of funding-rate impact on swing strategies (paper)** (Now, KRAKEN, doc): paper-only 2026-Q3 analysis
- **Multi-objective Pareto front visualizer for paper evolve** (Now, KRAKEN, toolchain): paper-only plotting tool for fitness results
- **Implement basic matrix multiply primitive in Skynet for linalg** (Now, ENGRES, code): exercises numerics capability; names linalg feature exercised
- **Write simple 2D physics simulator in SEAL with unit types** (Now, ENGRES, code): engineering app exercising units/dimensional analysis
- **Add dimensional-analysis checker stub to AI lang type system** (Now, ENGRES, code): language capability for engineering numerics
- **Draft spec for ODE stepper primitive in Skynet stdlib** (Next, ENGRES, doc): simulation stepping feature for future engineering apps
- **Implement vector dot-product in SEAL with test vectors** (Now, ENGRES, code): linalg primitive exercised by engineering calculator app
- **Write HDL register-map generator stub in AI lang** (Next, ENGRES, toolchain): EDA tooling exercising language HDL features
- **Add experiment logging harness to Skynet for research kits** (Now, ENGRES, code): dataset tooling for STEM research applications
- **Document interface for simulation timestep hook in SEAL** (Now, LANG, doc): supports engineering simulation apps
- **Extend Skynet kernel with basic linear-algebra syscall stub** (Next, M1, code): unblocks ENGRES linalg applications
- **Write minimal dataset loader example in SEAL** (Later, ENGRES, code): research tooling exercising package features
- **Add unit-test vectors for floating-point edge cases in Skynet** (Now, LANG, test): numerics rigor support for engineering apps
- **Draft spec for hardware register abstraction in CIOS languages** (Next, ENGRES, doc): hardware interfacing capability
- **Implement basic simulation step scheduler in Skynet** (Later, ENGRES, code): simulation stepping exercised by physics app
- **Add formatter rule for engineering numeric literals in AI lang** (Next, LANG, toolchain): supports numerics rigor in engineering code
- **Write gap report template for missing linalg ops in SEAL** (Now, ENGRES, doc): closure mechanism for engineering applications

### 2026-W49
- **Add MACD crossover detector to paper krakenbot indicator library** (Now, KRAKEN, code): Paper-only extension of existing evolve pipeline, no live data.
- **Add volume-weighted average price (VWAP) simulator to paper krakenbot** (Now, KRAKEN, code): Paper-only indicator for intraday strategy evaluation.
- **Add stochastic oscillator to paper krakenbot indicator set** (Now, KRAKEN, code): Paper-only addition for evolve candidates.
- **Build walk-forward stability report generator for paper strategies** (Now, KRAKEN, toolchain): PDF output from existing paper backtest logs.
- **Implement partial fill model in paper position sizing tests** (Now, KRAKEN, test): Simulated slippage scenarios for risk module.
- **Add on-balance volume (OBV) filter to paper evolve regime logic** (Now, KRAKEN, code): Paper-only extension of existing filters.
- **Generate synthetic order-book replay dataset for paper krakenbot** (Now, KRAKEN, code): Offline generator using historical ticks only.
- **Add Calmar ratio to paper fitness evaluation suite** (Now, KRAKEN, code): Paper-only risk-adjusted metric addition.
- **Paper analysis of weekend volatility patterns 2024-2026** (Now, KRAKEN, doc): Summary report from archived price data.
- **Implement Ichimoku cloud components for paper strategy backtests** (Now, KRAKEN, code): Paper-only indicator library expansion.
- **Create multi-objective Pareto front visualizer for paper evolve** (Now, KRAKEN, toolchain): Offline plotting tool using paper result logs.
- **Implement dimensional analysis types in Skynet numerics stdlib** (Now, ENGRES, code): Core language feature for engineering apps, paper only.
- **Add basic matrix multiply primitive to SEAL linalg module** (Now, ENGRES, code): Exercises new numerics capability in SEAL.
- **Write ODE stepper example app in Skynet for simulation research** (Now, ENGRES, code): Engineering application naming linalg and stepping features.
- **Draft units-aware calculator spec for AI lang testnet contracts** (Next, ENGRES, doc): Research doc for future SC engineering tooling.
- **Implement simple HDL gate netlist emitter in Recon** (Later, ENGRES, code): EDA feature exercise in CIOS language, testnet safe.
- **Add linear algebra solver stub to Skynet kernel math lib** (Next, ENGRES, code): Unblocks simulation apps; files gap report.
- **Write dataset loader helper in SEAL for experiment tooling** (Now, ENGRES, code): Research kit primitive naming dataset features.
- **Extend Skynet with basic register map reader for hardware sim** (Next, LANG, code): Builds on prior ENGRES work, M0 milestone.
- **Add syntax test vectors for AI lang type checker** (Now, LANG, test): Paper-only harness matching existing style.
- **Document SEAL journal hook contract for stdlib logging** (Now, LANG, doc): Matches prior integration design.
- **Add unit test for Skynet memory map parser** (Now, M0, test): Host-testable, follows existing extraction.
- **Write design note for simulation stepping API in SEAL** (Later, FUTURE, doc): Research doc naming numerics gaps.
- **Propose LSP extension for Skynet bytecode symbols** (Next, LANG, toolchain): Follows prior LSP stub work.

### 2026-W49
- **Paper Kraken: Implement volume-weighted average price (VWAP) simulator module** (Now, KRAKEN, code): paper-only backtest component for intraday strategies
- **Paper Kraken: Extend walk-forward with regime-switch penalty in fitness** (Now, KRAKEN, code): paper-only multi-objective risk adjustment
- **Paper Kraken: History study of 2025-Q4 BTC funding-rate spikes** (Now, KRAKEN, doc): paper-only volatility clustering analysis
- **Paper Kraken: Add position-sizing Monte-Carlo harness under drawdown caps** (Now, KRAKEN, test): paper-only risk module validation
- **Paper Kraken: Implement RSI mean-reversion filter for evolve candidates** (Now, KRAKEN, code): paper-only indicator addition to library
- **Paper Kraken: Add Kelly-criterion sizing variant to paper risk engine** (Now, KRAKEN, code): paper-only fitness and sizing improvement
- **Paper Kraken: Unit tests for ADX threshold gating in backtest loop** (Now, KRAKEN, test): paper-only test coverage for existing filter
- **Paper Kraken: Fitness ablation study on Sharpe vs Calmar weighting** (Now, KRAKEN, doc): paper-only research report on objective functions
- **Paper Kraken: Add Ichimoku cloud breakout signal to indicator suite** (Now, KRAKEN, code): paper-only library extension for evolve
- **Paper Kraken: Simulate latency impact on paper order fills** (Now, KRAKEN, test): paper-only execution model test harness
- **Paper Kraken: Rolling beta calculation against BTC benchmark in reports** (Now, KRAKEN, code): paper-only risk metric addition
- **Paper Kraken: History study of ETH/BTC ratio mean-reversion events** (Now, KRAKEN, doc): paper-only cross-pair analysis
- **Skynet: Add fixed-point numerics primitives with unit tags (ENGRES)** (Now, ENGRES, code): language capability for engineering apps; exercises numeric rigor
- **Skynet: Implement 3x3 matrix multiply example for linear solver stub (ENGRES)** (Now, ENGRES, code): linalg feature exercised by future simulation app
- **SEAL: Draft dimensional-analysis type checker spec (ENGRES)** (Now, ENGRES, doc): units feature design for engineering research kit
- **Skynet: ODE stepper with step-size control example (ENGRES)** (Now, ENGRES, code): simulation stepping exercised by STEM research kit
- **AI lang: Add basic HDL wire/reg emission template (ENGRES)** (Next, ENGRES, code): EDA feature for hardware-interfacing apps
- **SEAL: Add dataset loader stub for experiment tooling (ENGRES)** (Now, ENGRES, code): research tooling exercised by engineering application
- **Skynet: Write simple RC-filter simulator naming numeric units (ENGRES)** (Now, ENGRES, code): engineering app exercising units and simulation
- **AI lang: Extend compiler with basic matrix type for linalg apps (ENGRES)** (Next, ENGRES, toolchain): language capability unblocking engineering calculators
- **SEAL: Add journaled malloc trace example for kernel hook (ENGRES)** (Later, ENGRES, code): hardware-interfacing stub for future Borg tooling
- **Skynet: Minimal VFS read test vector for M3 milestone** (Now, M3, test): OS milestone test; paper only
- **SEAL: Write package manifest validator for hosted stdlib** (Next, LANG, toolchain): language packaging feature
- **Skynet: Add basic interrupt vector table stub for M1** (Later, M1, code): OS milestone work after M0
- **Recon: Add syntax checker for lab config files** (Later, LANG, toolchain): language tooling extension

### 2026-W49
- **Add MACD histogram filter to paper-evolve indicator set** (Now, KRAKEN, code): paper-only extension of existing evolve pipeline
- **Implement volume-weighted average price simulator for paper krakenbot** (Now, KRAKEN, code): paper-only backtest module, no live data
- **Add correlation-based pair filter to paper strategy evolution** (Now, KRAKEN, code): paper-only risk filter for evolve
- **Walk-forward optimization of position sizing parameters in paper engine** (Now, KRAKEN, test): paper-only validation harness
- **History study of funding rate regimes on Kraken perpetuals** (Now, KRAKEN, doc): paper-only report generation
- **Implement stochastic oscillator with signal line in paper indicator lib** (Now, KRAKEN, code): paper-only addition to existing library
- **Add Kelly criterion approximation to paper risk sizing module** (Now, KRAKEN, code): paper-only calculation, no live orders
- **Multi-timeframe EMA crossover backtest runner for paper strategies** (Now, KRAKEN, test): paper-only chained walk-forward test
- **Paper study of volatility clustering persistence after FOMC events** (Now, KRAKEN, doc): historical analysis only
- **Introduce Pareto front tracking to paper evolve fitness** (Now, KRAKEN, code): paper-only multi-objective extension
- **Add Ichimoku cloud filter stub to paper krakenbot indicators** (Now, KRAKEN, code): paper-only skeleton for later expansion
- **Simulate slippage model from order book depth in paper backtests** (Now, KRAKEN, code): paper-only execution simulation
- **Implement basic matrix multiply with static unit checking in Skynet** (Now, ENGRES, code): exercises numerics and units; writes gap report
- **Draft spec for dimensional analysis pass in AI lang type checker** (Now, ENGRES, doc): capability research feeding future compiler work
- **Add vector norm primitives to Skynet stdlib with test vectors** (Now, ENGRES, code): numerics rigor; used by simulation apps
- **Write HDL register generator stub in Recon for testnet FPGA sim** (Next, ENGRES, toolchain): EDA feature exercised by hardware interface example
- **Implement dataset loader with checksum verification in SEAL** (Now, ENGRES, code): experiment tooling; names dataset feature
- **Add basic linear solver example in AI lang naming linalg support** (Next, ENGRES, code): engineering application closing prior gap report
- **Extend Skynet kernel test harness with simulation step counter** (Now, LANG, test): supports M0 milestone
- **Write minimal VFS stat stub design note for M3** (Next, M3, doc): OS research doc only
- **Document AI lang numeric literal syntax for engineering use** (Now, LANG, doc): supports ENGRES apps
- **Propose LSP completion item skeleton for SEAL** (Later, LANG, toolchain): language server work after current LSP stubs
- **Add unit test for Skynet memory map edge cases** (Now, M0, test): host-testable, follows existing extract job
- **Draft experiment log format for CIOS research kit in SEAL** (Next, ENGRES, doc): dataset tooling spec

### 2026-W49
- **Implement maximum drawdown metric in paper evolve fitness** (Now, KRAKEN, code): paper-only extension to fitness evaluation.
- **Add RSI divergence filter to paper strategy evolution** (Now, KRAKEN, code): paper-only filter for candidate strategies.
- **Extend paper backtest reports with Calmar ratio** (Now, KRAKEN, code): paper-only metric addition.
- **Paper study of overnight gap patterns on major pairs** (Now, KRAKEN, doc): historical volatility research.
- **Add multi-timeframe EMA crossover to paper indicator library** (Now, KRAKEN, code): paper-only extension.
- **Unit tests for paper position sizing under volatility scaling** (Now, KRAKEN, test): paper-only risk tests.
- **Add stochastic oscillator to paper Krakenbot indicators** (Now, KRAKEN, code): paper-only library addition.
- **Walk-forward optimization of paper strategy parameters on 2026-Q2 data** (Now, KRAKEN, test): paper-only backtest harness extension.
- **Paper study of liquidity clustering during high-impact events** (Now, KRAKEN, doc): historical analysis only.
- **Implement profit-factor weighting in paper evolve fitness** (Now, KRAKEN, code): paper-only multi-objective adjustment.
- **Add pivot point levels to paper Krakenbot indicator set** (Now, KRAKEN, code): paper-only technical indicator.
- **Implement dimensional analysis types in Skynet numerics module** (Now, ENGRES, code): language capability for engineering apps, paper only.
- **Write linear algebra primitives spec for SEAL stdlib** (Now, ENGRES, doc): design for matrix ops in CIOS language.
- **Build simple physics stepper simulator in Skynet** (Now, ENGRES, code): simulation stepping example naming numerics feature.
- **Draft units-aware calculator example in AI lang** (Next, ENGRES, code): engineering app exercising type system.
- **Add HDL gate primitives stub to Reptilian test vectors** (Later, ENGRES, test): EDA feature exploration, testnet safe.
- **Implement basic matrix solver in SEAL for research kit** (Next, ENGRES, code): linalg capability with gap report output.
- **Add kernel syscall example for hardware timer in Skynet** (Next, LANG, code): OS interface stub.
- **Document M0 boot sequence for CIOS OS** (Now, M0, doc): milestone spec update.
- **Write unit tests for Skynet bytecode dispatch** (Now, M0, test): matches existing interpreter style.
- **Draft simulation stepping API for engineering apps in SEAL** (Next, ENGRES, doc): capability closure for STEM kit.

### 2026-W49
- **Paper history study of 2026-Q2 BTC drawdown clusters** (Now, KRAKEN, doc): Offline analysis of public historical data only.
- **Add max drawdown and Calmar ratio to paper fitness** (Now, KRAKEN, code): Extend paper evolve evaluation metrics.
- **Walk-forward backtest of RSI mean-reversion paper strategy** (Now, KRAKEN, test): Paper-only harness using existing data sets.
- **History study of ETH/BTC basis volatility 2025-2026** (Now, KRAKEN, doc): Paper analysis of public tick data.
- **Implement Pareto front multi-objective fitness for paper evolve** (Now, KRAKEN, code): Paper-only optimization extension.
- **Add session-based volume profile indicator to paper pipeline** (Now, KRAKEN, code): Paper-only indicator for krakenbot.
- **Paper backtest of dual-timeframe EMA crossover filter** (Now, KRAKEN, test): Offline strategy validation only.
- **Study of overnight gap statistics on BTC/USDT paper data** (Now, KRAKEN, doc): Historical paper analysis.
- **Add regime-switch fitness weighting to paper evolve** (Now, KRAKEN, code): Paper-only adaptive fitness.
- **Paper-only Monte-Carlo stress test harness for krakenbot** (Now, KRAKEN, test): Synthetic data backtests.
- **Implement 2D matrix ops with unit checking in Skynet (ENGRES)** (Now, ENGRES, code): Numerics + dimensional analysis in CIOS language.
- **Build simple orbital mechanics stepper in SEAL (ENGRES)** (Now, ENGRES, code): Simulation stepping exercising linalg.
- **Add fixed-point decimal type to AI lang numerics (ENGRES)** (Now, ENGRES, code): Rigorous numerics feature for engineering apps.
- **Draft spec for HDL gate primitives in Skynet (ENGRES)** (Next, ENGRES, doc): EDA capability design doc.
- **Write unit-test harness for SEAL linear algebra module** (Now, LANG, test): Language stdlib test coverage.
- **Document CIOS journal hook contract for Reptilian** (Now, LANG, doc): OS/language interface spec.
- **Implement basic VFS stub in Skynet C backend** (Next, M1, code): Early OS milestone work.
- **Add dataset loader helper to SEAL stdlib (ENGRES)** (Now, ENGRES, code): Experiment tooling in CIOS language.
- **Write minimal physics integrator example in Skynet (ENGRES)** (Now, ENGRES, code): Simulation app naming numerics feature.
- **Extend AI lang type checker with dimension annotations** (Next, LANG, code): Language capability for engineering use.
- **Paper testnet SC deployment script using local VM only** (Now, SC, test): Testnet verification harness.
- **Design doc for dimensional analysis pass in AI lang (ENGRES)** (Now, ENGRES, doc): Language feature enabling engineering apps.

### 2026-W49
- **Paper Kraken: Extend walk-forward backtest with volatility regime splits** (Now, KRAKEN, test): paper-only cross-validation enhancement on historical sets.
- **Paper Kraken: Implement position sizing Monte-Carlo simulator** (Now, KRAKEN, code): paper-only risk sizing under drawdown constraints.
- **Paper Kraken: History study of 2025 BTC funding rate cycles** (Now, KRAKEN, doc): paper-only analysis of past funding patterns.
- **Paper Kraken: Add RSI divergence filter to candidate pruning** (Now, KRAKEN, code): paper-only evolve improvement, no execution.
- **Paper Kraken: Multi-objective fitness Pareto front reporter** (Now, KRAKEN, code): paper-only reporting tool for strategy trade-offs.
- **Paper Kraken: Stochastic oscillator library module for backtests** (Now, KRAKEN, code): paper-only indicator addition.
- **Paper Kraken: Rolling maximum drawdown constraint in evolve loop** (Now, KRAKEN, test): paper-only risk guard test harness.
- **Paper Kraken: 2024-2026 correlation study between altcoins and BTC** (Now, KRAKEN, doc): paper-only historical correlation report.
- **Paper Kraken: Volume profile node detection for entry filters** (Now, KRAKEN, code): paper-only evolve feature.
- **Paper Kraken: Calmar ratio addition to fitness evaluation** (Now, KRAKEN, code): paper-only performance metric.
- **Paper Kraken: Bootstrap resampling backtest validator** (Now, KRAKEN, test): paper-only statistical validation routine.
- **Paper Kraken: On-balance volume indicator for paper pipeline** (Now, KRAKEN, code): paper-only indicator implementation.
- **Paper Kraken: Session-based performance attribution report** (Now, KRAKEN, doc): paper-only breakdown of intraday vs overnight results.
- **Skynet: numerics module with fixed-point arithmetic and units tags (ENGRES)** (Now, ENGRES, code): exercises dimensional analysis for engineering simulators.
- **SEAL: linear algebra primitives for matrix solvers (ENGRES)** (Now, ENGRES, code): written in SEAL, names linalg capability exercised.
- **AI lang: simulation stepper with event queue for physical models (ENGRES)** (Now, ENGRES, code): engineering app exercising stepping and HDL-adjacent timing.
- **Skynet: dataset loader stub with checksum validation (ENGRES)** (Now, ENGRES, toolchain): research tooling for experiment reproducibility.
- **SEAL: basic HDL netlist emitter for gate-level simulation (ENGRES)** (Next, ENGRES, code): engineering application naming HDL feature exercised.
- **Skynet: dimensional analysis checker in type system (ENGRES)** (Next, ENGRES, code): language capability for safe engineering calculations.
- **AI lang: experiment harness emitting gap reports for missing numerics** (Now, ENGRES, test): app written in AI lang that files capability gaps.
- **SEAL: simple ODE integrator example for physics simulation (ENGRES)** (Later, ENGRES, code): engineering app naming simulation stepping.
- **Skynet: memory-mapped file API stub for large dataset handling** (Next, M1, code): OS milestone support, paper only.
- **SEAL: package manifest validator for stdlib extensions** (Next, LANG, toolchain): language packaging support.
- **Skynet: kernel syscall table documentation update** (Now, M0, doc): early milestone documentation.
- **Reptilian: local consensus test vector generator (testnet)** (Next, SC, test): testnet-only vector creation.
- **AI lang: closed-loop safety governor design note** (Now, LANG, doc): language research doc.

### 2026-W50
- **Paper study of overnight gap patterns on crypto pairs** (Now, KRAKEN, doc): Historical analysis report, paper/testnet safe.
- **Implement position sizing based on volatility targeting in paper evolve** (Now, KRAKEN, code): Risk module extension for paper strategies only.
- **Add Calmar ratio to paper fitness evaluation** (Now, KRAKEN, code): New metric in evolve, paper-only.
- **Walk-forward optimization of EMA periods for paper strategies** (Now, KRAKEN, test): Parameter sweep harness, paper/testnet safe.
- **Historical analysis of flash crash events impact on backtests** (Now, KRAKEN, doc): Study report using archived data only.
- **Add Fibonacci retracement levels simulator to paper engine** (Now, KRAKEN, code): Chart pattern module for paper krakenbot.
- **Multi-timeframe confirmation filter for paper krakenbot** (Now, KRAKEN, code): Filter logic addition, paper-only.
- **Enhance risk module with correlation-adjusted exposure** (Now, KRAKEN, code): Paper evolve risk adjustment.
- **Study of weekend effect in BTC historical data** (Now, KRAKEN, doc): Volatility pattern report, paper-only.
- **Implement Ichimoku cloud indicator for paper strategies** (Now, KRAKEN, code): New indicator in paper library.
- **Add profit factor and recovery factor to reports** (Now, KRAKEN, code): Metrics extension for paper krakenbot.
- **Nested walk-forward analysis for parameter robustness** (Now, KRAKEN, test): Advanced validation runner, paper/testnet safe.
- **Design matrix multiplication primitive with dimensional analysis in SEAL** (Now, ENGRES, code): Numerics capability exercise in SEAL, paper safe.
- **Build simple physics simulator using linalg in Skynet** (Now, ENGRES, code): Engineering app naming linalg feature.
- **Specify HDL gate primitives for AI lang EDA extension** (Next, ENGRES, doc): Language capability spec for EDA.
- **Implement numerical integration stepper in Reptilian** (Now, ENGRES, code): Simulation stepping in Reptilian.
- **Write dataset loader tool exercising Skynet file I/O** (Next, ENGRES, toolchain): Research tooling app in Skynet.
- **Add units-aware calculator app in SEAL** (Now, ENGRES, code): Units feature demo application.
- **Draft experiment logging spec for CIOS research kit** (Now, ENGRES, doc): Dataset tooling design doc.
- **Add linear algebra module stub to Skynet stdlib** (Next, ENGRES, code): Linalg capability addition.
- **Engineering app: 2D vector field visualizer in SEAL** (Now, ENGRES, code): Simulation app naming linalg.
- **Hardware interface stub for sensor data in Reptilian** (Next, ENGRES, code): Hardware interfacing stub.
- **Gap report closure: add complex number support to AI lang** (Now, ENGRES, code): Numerics closure for engineering apps.
- **STEM research kit: basic stats module in Skynet** (Now, ENGRES, toolchain): Research tooling exercising numerics.
- **Implement bytecode interpreter loop extension for kernel syscalls** (Next, M0, code): OS milestone follow-on, testnet safe.
- **Add test vectors for local chain consensus in Reptilian** (Now, SC, test): Testnet SC verification only.

### 2026-W50
- **Add MACD crossover filter to paper-evolve candidate pruning** (Now, KRAKEN, code): Paper-only extension to existing evolve pipeline.
- **Implement volatility-targeted position sizing simulator for paper krakenbot** (Now, KRAKEN, code): Paper-only risk module using historical stddev.
- **Add dual-timeframe EMA slope regime detector to paper backtests** (Now, KRAKEN, code): Paper-only indicator for strategy filtering.
- **Extend paper fitness with Calmar ratio and max-drawdown penalty** (Now, KRAKEN, code): Paper-only multi-objective metric addition.
- **Paper study of BTC/USDT overnight gap statistics 2024-2026** (Now, KRAKEN, doc): Historical analysis using public data only.
- **Add Parabolic SAR trailing logic to paper krakenbot engine** (Now, KRAKEN, code): Paper-only stop simulator.
- **Build walk-forward parameter stability report generator for paper strategies** (Now, KRAKEN, toolchain): Paper-only PDF output from existing harness.
- **Add session-based volume profile indicator to paper indicator library** (Now, KRAKEN, code): Paper-only addition for intraday filters.
- **Paper history study of funding-rate impact on perpetual basis** (Now, KRAKEN, doc): Public data analysis, no live feeds.
- **Add triple-barrier labeling to paper backtest labeler** (Now, KRAKEN, code): Paper-only ML feature extraction step.
- **Implement rolling beta vs BTC for paper strategy reports** (Now, KRAKEN, code): Paper-only regression metric.
- **Paper study of realized vs implied volatility spread on Kraken pairs** (Now, KRAKEN, doc): Historical dataset analysis only.
- **Skynet: Add fixed-point numeric type with unit annotations (ENGRES)** (Now, ENGRES, code): Language capability for dimension-safe numerics in simulators.
- **Recon: Implement basic matrix multiply primitive for linalg apps (ENGRES)** (Now, ENGRES, code): Exercises new numeric feature in engineering app.
- **SEAL: Draft units/dimensional analysis stdlib module spec (ENGRES)** (Now, ENGRES, doc): Design for future simulation stepping.
- **AI lang: Add simple event-queue simulation stepper example (ENGRES)** (Now, ENGRES, code): Engineering application exercising AI lang features.
- **Skynet: HDL netlist emitter stub for gate-level models (ENGRES)** (Next, ENGRES, code): Hardware interfacing capability in CIOS language.
- **Write test vectors for Skynet fixed-point arithmetic edge cases** (Now, LANG, test): Supports ENGRES numerics work.
- **SEAL: Add journal hook example for kernel malloc trace (ENGRES)** (Next, ENGRES, code): Engineering app closing gap on logging feature.
- **Recon: Basic dataset loader stub for experiment tooling (ENGRES)** (Later, ENGRES, code): Research kit primitive in CIOS language.
- **Document AI lang type-checker contract for numeric literals** (Now, LANG, doc): Supports future ENGRES linalg work.
- **Skynet: Simulation step scheduler skeleton (ENGRES)** (Next, ENGRES, code): Core stepping feature exercised by physical model apps.
- **Add unit test for SEAL package import of numeric module** (Now, LANG, test): Bootstrap for ENGRES capabilities.
- **AI lang: Vesting schedule template generator for testnet SC** (Next, SC, smart-contract): Testnet-only template exercising language feature.
- **Recon: Simple CSV experiment result exporter (ENGRES)** (Later, ENGRES, toolchain): Dataset tooling in CIOS language.

### 2026-W50
- **Implement multi-objective Pareto front selection in paper-evolve fitness** (Now, KRAKEN, code): paper-only evolution improvement using existing backtest harness
- **Paper study of overnight gap effects on BTC/USDT strategies** (Now, KRAKEN, doc): historical analysis using public test data only
- **Extend walk-forward backtest with regime-stratified reporting** (Now, KRAKEN, test): paper-only harness addition using existing runner
- **History study of volume profile impact on paper strategy drawdowns** (Now, KRAKEN, doc): offline analysis of public historical datasets
- **Implement RSI divergence detector for paper-evolve candidate filtering** (Now, KRAKEN, code): paper-only indicator addition
- **Paper backtest of volatility breakout variants using ATR bands** (Now, KRAKEN, test): chained subtask after existing ATR work, paper-only
- **Study of weekend vs weekday performance differentials in paper strategies** (Now, KRAKEN, doc): historical data study, testnet safe
- **Add position sizing grid search to paper-evolve optimization loop** (Now, KRAKEN, code): paper-only fitness enhancement
- **Implement Calmar ratio calculation for paper krakenbot evaluation** (Now, KRAKEN, code): paper-only risk metric addition
- **Paper study of flash crash recovery patterns on ETH/USDT** (Now, KRAKEN, doc): offline historical analysis
- **Add session-based filter (Asian/London/NY) to paper krakenbot engine** (Now, KRAKEN, code): paper-only timing logic extension
- **SEAL: units-aware linear algebra primitives for simulation kernels** (Now, ENGRES, code): language capability for numerics rigor exercised by future simulators
- **Skynet: basic fixed-point numeric type with dimensional tags** (Now, ENGRES, code): core language feature for engineering apps
- **Engineering app: 1D heat diffusion simulator in SEAL exercising units** (Now, ENGRES, code): names units and simulation stepping features
- **AI lang: add matrix multiply intrinsic for linalg workloads** (Next, ENGRES, toolchain): enables later ENGRES apps, testnet safe
- **SEAL: simple ODE solver library with step-size control** (Now, ENGRES, code): simulation capability; files gap report for missing numeric ops
- **Skynet: HDL gate-level netlist emitter stub** (Next, ENGRES, code): EDA feature for hardware interfacing roadmap
- **Engineering app: basic circuit timing analyzer in AI lang** (Later, ENGRES, code): exercises HDL emitter and linalg; part A of EDA kit
- **Write SEAL vs Skynet numerics capability comparison doc** (Now, LANG, doc): research slice feeding ENGRES decisions
- **Add test vectors for Skynet fixed-point arithmetic edge cases** (Now, LANG, test): supports ENGRES numeric work
- **Recon: add static analysis pass for unused import detection** (Later, LANG, toolchain): language tooling job
- **Skynet: extend bytecode interpreter with basic floating-point ops** (Next, M0, code): prerequisite for later ENGRES simulation work
- **Document CIOS journal hook contract for engineering experiment logging** (Now, LANG, doc): supports ENGRES research kit
- **Add unit test harness for SEAL dimensional analysis checker** (Now, LANG, test): language feature test for ENGRES

### 2026-W50
- **Implement maximum drawdown simulator in paper evolve** (Now, KRAKEN, code): Paper-only risk metric for strategy evaluation.
- **Extend paper fitness with profit-factor weighting** (Now, KRAKEN, code): Paper-only multi-objective evolve update.
- **Build RSI threshold backtest harness for paper strategies** (Now, KRAKEN, test): Paper-only test runner extension.
- **Paper study of volume profile clustering on 2026-Q4 data** (Now, KRAKEN, doc): Paper-only historical volatility report.
- **Implement position sizing Monte-Carlo for paper risk module** (Now, KRAKEN, code): Paper-only simulation of sizing variants.
- **Walk-forward parameter stability report for existing paper strategies** (Now, KRAKEN, doc): Paper-only analysis of parameter drift.
- **Add ADX filter refinement to paper regime detection** (Now, KRAKEN, code): Paper-only extension of existing filter.
- **Fitness function ablation test suite for paper evolve** (Now, KRAKEN, test): Paper-only unit tests on weighting variants.
- **Implement VWAP deviation indicator for paper krakenbot** (Now, KRAKEN, code): Paper-only indicator addition.
- **Skynet: add fixed-point matrix multiply primitive (ENGRES)** (Now, ENGRES, code): Numerics capability exercised by future simulators.
- **SEAL: dimensional units checker stub in type system (ENGRES)** (Now, ENGRES, code): Language feature for engineering apps.
- **Write linear-algebra simulator skeleton in Skynet (ENGRES)** (Now, ENGRES, code): Engineering application naming matrix ops.
- **Draft HDL gate-level netlist emitter for AI lang (ENGRES)** (Next, ENGRES, doc): EDA tooling research in CIOS language.
- **Add simulation stepper API to SEAL stdlib (ENGRES)** (Now, ENGRES, code): Stepping primitive for physics/EDA apps.
- **Skynet: implement basic vector norm in numerics module** (Now, ENGRES, code): Core linalg building block.
- **Document gap report format for engineering apps (ENGRES)** (Now, ENGRES, doc): Standard template for feature requests.
- **AI lang: add test vectors for complex arithmetic (ENGRES)** (Next, ENGRES, test): Closes prior gap report on complex support.
- **Skynet: basic VFS inode stub for M1 milestone** (Later, M1, code): Early OS capability, testnet only.
- **Add LSP hover provider skeleton for Skynet (LANG)** (Next, LANG, toolchain): Language server extension.
- **SEAL: package manifest validator unit test** (Now, LANG, test): Package manager support test.
- **Recon: add static analysis pass for journal calls** (Later, LANG, code): Kernel syscall verification helper.

### 2026-W50
- **Add MACD crossover detector to paper krakenbot indicators** (Now, KRAKEN, code): paper-only extension of existing indicator set, no live data
- **Implement paper-only Monte Carlo robustness tester for evolve candidates** (Now, KRAKEN, test): walk-forward style simulation using historical testnet feeds only
- **Paper study of 2025-Q4 BTC correlation with altcoin baskets** (Now, KRAKEN, doc): historical analysis report using public test data
- **Build paper-only order-book replay engine for krakenbot strategies** (Now, KRAKEN, code): testnet-safe replay using archived tick data
- **Add RSI mean-reversion filter to paper evolve candidate pool** (Now, KRAKEN, code): indicator extension for regime-aware selection
- **Generate paper krakenbot equity curve comparison report across 10 strategies** (Now, KRAKEN, doc): automated summary using existing backtest outputs
- **Implement paper-only Kelly criterion position sizer variant** (Now, KRAKEN, code): risk module addition under simulated capital limits
- **History study of overnight gap patterns on ETH/USDT testnet data** (Now, KRAKEN, doc): statistical report for krakenbot strategy tuning
- **Add dual-timeframe EMA confirmation to paper krakenbot engine** (Now, KRAKEN, code): indicator library extension for walk-forward tests
- **Paper-only genetic algorithm hyperparameter sweep for evolve fitness** (Now, KRAKEN, test): chained subtask A of larger optimization study
- **Add commodity channel index (CCI) to paper krakenbot indicator set** (Now, KRAKEN, code): simple addition for multi-indicator backtests
- **Write unit tests for paper krakenbot stop-loss variant matrix** (Now, KRAKEN, test): coverage for existing risk simulator paths
- **Paper study of slippage impact on high-frequency krakenbot variants** (Now, KRAKEN, doc): analysis using synthetic testnet order flow
- **Implement linear solver primitive in Skynet numerics module** (Now, ENGRES, code): exercises matrix ops for STEM kit; names linalg feature
- **Build 2D physics stepping simulator in SEAL using units types** (Now, ENGRES, code): simulation app exercising dimensional analysis and stepping
- **Draft spec for HDL gate primitives in AI lang for EDA tooling** (Next, ENGRES, doc): language capability gap report for hardware interfacing
- **Add dataset loader stub to Skynet stdlib for experiment tooling** (Now, ENGRES, code): research kit component naming dataset feature exercised
- **Write minimal linalg benchmark app in Recon exercising vector ops** (Next, ENGRES, code): application that files gap report for missing matrix multiply
- **Extend Skynet kernel with basic simulation timestep scheduler** (Later, ENGRES, code): OS milestone unblock; names simulation stepping capability
- **Document Skynet memory map API for host unit testing** (Now, M0, doc): closes gap from existing boot parser work
- **Implement SEAL package manifest linter as toolchain job** (Next, LANG, toolchain): stdlib support unblocking hosted package manager
- **Add basic vector norm function to Skynet numerics for ENGRES apps** (Now, ENGRES, code): capability addition named by downstream simulator apps

### 2026-W50
- **Extend paper evolve with maximum adverse excursion metric** (Now, KRAKEN, code): fitness evaluation addition, paper-only
- **Paper study of overnight gap statistics on ETH/USDT 2024-2026** (Now, KRAKEN, doc): static historical report generation
- **Implement multi-timeframe alignment filter for paper evolve** (Now, KRAKEN, code): rolling window extension, paper strategies only
- **Generate paper backtest report on RSI divergence patterns** (Now, KRAKEN, doc): offline analysis of historical data
- **Add Kelly criterion position sizing variant to paper risk module** (Now, KRAKEN, code): simulation-only extension
- **Walk-forward stability test for existing paper EMA crossover strategy** (Now, KRAKEN, test): parameter robustness check, paper-only
- **Paper study of volatility clustering on ETH/USDT Q4 2025** (Now, KRAKEN, doc): static dataset report
- **Implement drawdown duration penalty in paper fitness function** (Now, KRAKEN, code): multi-objective weighting addition
- **Add stochastic oscillator to paper krakenbot indicator suite** (Now, KRAKEN, code): backtest library extension
- **Historical study of funding rate impact on paper perpetual strategies** (Now, KRAKEN, doc): offline analysis report
- **Refine paper evolve with regime-switch fitness weighting** (Now, KRAKEN, code): conditional backtest logic, paper-only
- **Skynet: numerics module extension with matrix multiply and fixed-point linalg (ENGRES)** (Now, ENGRES, code): exercises new linalg capability in engineering simulator
- **SEAL: draft simulation stepper with dimensional units for physics toy model (ENGRES)** (Now, ENGRES, code): names units feature exercised by app
- **AI lang: HDL stub generator for simple gate-level netlist (ENGRES)** (Now, ENGRES, code): EDA feature exercise, testnet SC compatible
- **Write engineering calculator in Skynet exercising fixed-point and units (ENGRES)** (Now, ENGRES, code): app files gap report for missing numerics
- **Skynet: add basic dataset loader stub for experiment tooling (ENGRES)** (Next, ENGRES, code): supports research kit apps
- **Draft spec for linear algebra primitives in SEAL stdlib (ENGRES)** (Now, ENGRES, doc): capability closure for simulation apps
- **Implement toy circuit simulator in AI lang exercising HDL features (ENGRES)** (Next, ENGRES, code): names EDA primitives used
- **Add unit-test harness for Skynet simulation stepper edge cases** (Now, M0, test): host-testable, matches existing style
- **Document SEAL journal hook contract for engineering logging** (Now, LANG, doc): paper-only research note
- **Skynet: extend bytecode interpreter with syscall stub for simulation step** (Next, M0, code): part B of prior interpreter work
- **Skynet: memory map unit test extension for boot parser** (Now, M0, test): matches prior extraction
- **Draft spec for dimensional analysis closure in engineering apps (ENGRES)** (Next, ENGRES, doc): follows gap reports from numerics work

### 2026-W50
- **Paper study of overnight gap frequency on major Kraken pairs 2025-2026** (Now, KRAKEN, doc): Historical analysis only; testnet safe.
- **Add volume-weighted average price (VWAP) simulator to paper krakenbot engine** (Now, KRAKEN, code): Paper execution model only.
- **Walk-forward backtest of RSI+volume filter variants on BTC/USDT paper data** (Now, KRAKEN, test): Uses existing paper harness; no real orders.
- **Paper history study of flash-crash recovery times on Kraken 2024-2026** (Now, KRAKEN, doc): Pure historical research.
- **Extend paper risk module with Kelly-criterion position sizing stub** (Now, KRAKEN, code): Simulation only; no live sizing.
- **Generate synthetic regime-shift dataset for paper strategy stress testing** (Now, KRAKEN, toolchain): Offline data generation.
- **Paper backtest of Bollinger-band mean-reversion with ADX confirmation** (Now, KRAKEN, test): Extends prior ATR work; paper only.
- **Implement drawdown-duration metric in paper krakenbot reports** (Now, KRAKEN, code): Adds reporting feature for existing engine.
- **Study of weekend vs intraday volatility clustering on ETH/USDT paper data** (Now, KRAKEN, doc): Historical analysis only.
- **Fitness-function ablation study across 50 paper-evolve runs** (Now, KRAKEN, test): Uses existing paper harness.
- **Skynet: Add fixed-point numeric primitive with unit tags (ENGRES)** (Now, ENGRES, code): Exercises numerics rigor; paper only.
- **SEAL: 2D rigid-body physics stepper exercising dimensional analysis (ENGRES)** (Now, ENGRES, code): Written in SEAL; names units feature.
- **Skynet: Implement basic matrix multiply kernel for linalg roadmap (ENGRES)** (Now, ENGRES, code): Supports future simulation apps.
- **Write SEAL vs Skynet simulation-stepping capability gap report (ENGRES)** (Now, ENGRES, doc): Feeds engineering app closure process.
- **Skynet: HDL netlist-to-Verilog emitter stub (ENGRES)** (Next, ENGRES, code): Exercises HDL feature; no hardware.
- **SEAL: Build 1D wave-equation simulator naming linalg and units (ENGRES)** (Next, ENGRES, code): Written in SEAL; reports missing features.
- **Add unit-test harness for Skynet fixed-point arithmetic edge cases** (Now, LANG, test): Matches existing test style.
- **Draft minimal OS VFS interface spec for M3 milestone** (Later, M3, doc): Research doc only.
- **Recon: Add static analysis stub for language import cycles** (Next, LANG, toolchain): Paper-only tooling.
- **AI lang: Extend testnet deployment checker with event-log assertions** (Next, SC, test): Local VM only.
- **Skynet: Design doc for SMP scheduler primitives (M2)** (Later, M2, doc): Early milestone planning.
- **SEAL: Add basic linear-algebra module skeleton** (Next, LANG, code): Supports ENGRES apps.
- **Write engineering-research strategy update for numerics focus (ENGRES)** (Now, ENGRES, doc): Updates existing strategy doc.
