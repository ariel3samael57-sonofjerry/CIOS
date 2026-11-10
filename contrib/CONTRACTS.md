# Contract adoption plan

SEAL, Reptilian, and ai-lang stay languages. This note maps what each snapshot already does onto the CIOS 0.99.0 contracts in [`docs/contracts/`](../docs/contracts/README.md), and names the OS work that should stop. Gaps the contract notes mark as unknown stay unknown. This plan does not add a syscall, a package magic, or an agent envelope.

## Telemetry log

The persisted log is the journal file. `journal_flush` writes oldest-first lines of the form `TAG message\n`. The tag is `INF`, `WRN`, `ERR`, or `DBG`. The message is at most 79 characters. `journal_load` reads at most 2047 bytes from `var/log/cios.log` (or `cios.log` if that fails), and it treats a line as tagged only when the fourth byte is a space. There is no timestamp, pid, sequence number, checksum, or JSON schema. The observe ring and `telem_sample` stay in memory. `learn_export` writes a 40-byte `LRN1` weight image, not a sample log. See [`docs/contracts/telemetry-log.md`](../docs/contracts/telemetry-log.md).

| Project | What it has | What it should use |
|---------|-------------|--------------------|
| SEAL | No journal. `std/os.seal` and `std/net.seal` talk to host `write` / TCP builtins. | `contrib/seal/cios_journal.py` emits and parses the journal text. Host programs that need a log call that helper. They do not grow a SEAL log format. |
| Reptilian | No journal file of its own. `rept-wire` frames JSON with a big-endian length prefix (`crates/rept-wire/src/transport.rs`). That is language RPC, not telemetry. | `contrib/reptilian/cios_journal.py` calls the SEAL helper. `runtime_log` appends one `TAG message\n` line. The JSON frame stays inside the language runtime. |
| ai-lang | `src/manifest.ts` writes an `ai_version` build manifest (source hash, `infer` calls, effects). That is a compiler audit file, not `var/log/cios.log`. | `contrib/ai-lang/cios_journal.py` calls the SEAL helper. `note_infer` writes one journal line. The manifest file stays a compiler artifact. |
| cios_finance | No journal of its own. Host package under `contrib/finance`. | `contrib/finance/cios_finance/journal.py` calls the SEAL helper. Messages start with `fin` and stay within 79 characters. |

`contrib/seal/cios_journal.py` is the only formatter. `python3 contrib/seal/tests/test_cios_journal.py` checks tags, the 79-character clip, the NUL stop, oldest-first flush, the 64-entry ring, the 2047-byte load cap, and the loader's fourth-byte rule. An empty message flushes as `INF \n` and is dropped on load, which is what `journal_log` / `journal_load` do.

`contrib/reptilian/cios_journal.py` and `contrib/ai-lang/cios_journal.py` bind that same module. Their tests check the functions are defined in the SEAL module, that a ring round-trips, and that a `rept-wire` JSON frame and an ai-lang manifest are not canonical journal files. Run them with `python3 contrib/reptilian/tests/test_cios_journal.py` and `python3 contrib/ai-lang/tests/test_cios_journal.py`.

## Agent message

0.99.0 has no on-wire agent message. Nothing serializes `enum agent_action`. The readable value is the C string from `agent_last_msg()`: a 48-byte buffer, at most 47 characters plus a NUL. An empty buffer reads as `(idle)`. With policy enforcement on, `learn_hint_agent` (`kernel/learn.c`) returns 0 or 1: a hint above 1 is clamped to 1, and a failed `policy_check(17)` forces 0. `agent_tick` stores `agent: idle (learn)` or `agent: observe (learn)` for those values, and `agent: aggressive (learn)` if a hint above 1 is passed in anyway. With enforcement off it stores `agent: policy off`. See [`docs/contracts/agent-message.md`](../docs/contracts/agent-message.md).

| Project | What it has | What it should use |
|---------|-------------|--------------------|
| SEAL | No agent status string. | A later hook can check those strings. It must not invent a frame around `AGENT_OBSERVE` or the other unused enum values. |
| Reptilian | `ClientMessage` / `ServerMessage` in `crates/rept-wire/src/message.rs` (`Load`, `Spawn`, `Invoke`, `Reply`, `Error`) over length-prefixed JSON. Agents here are language actors (`spawn`, `send`). | That RPC stays a Reptilian runtime detail. It is not the CIOS agent message. Stop adding CIOS-facing fields, magics, or versions to it. |
| ai-lang | No agent status. `effect(infer)` is a language effect. | Do not record inference as an agent envelope. |

No agent hook is implemented in this change.

## Userland ABI

Syscall numbers and the three entry sequences (`int $0x80`, `svc #0`, `ecall`) live in [`docs/contracts/userland-abi.md`](../docs/contracts/userland-abi.md). Three arguments, a `uint64_t` return, and `-1` for denial or an unknown number. No `errno` table.

| Project | What it has | What it should use |
|---------|-------------|--------------------|
| SEAL | `std/os.seal` declares host `write` and `exit`, plus builtins such as `env_get` and `process_spawn`. `examples/hello_syscall.seal` calls `write(1, ptr, len)`. `std/net.seal` uses interpreter TCP builtins, not `SYS_SOCKET` (32) through `SYS_ACCEPT` (39). | When a SEAL program targets CIOS, call the numbers in `kernel/include/syscall.h` with that arch's registers. `SYS_WRITE` is 1. Keep the host builtins for host runs. Do not add a second number table. |
| Reptilian | `rept kernel` is a freestanding image. `crates/rept-native/csrc/freestanding.c` drives COM1, port I/O, `hlt` / `cli` / `sti`, and MSRs. `rept-elf` loads its own ELF. `docs/12-os-roadmap.md` plans an IDT, paging, a VFS, and a block device. | Userland Reptilian should enter through the CIOS ABI. Stop extending the freestanding runtime into another kernel (IDT, paging, VFS, block device, drivers). Serial `print` on COM1 is that image's own console, not `SYS_WRITE`. |
| ai-lang | The transpiler emits TypeScript for a host Node process. No syscall numbers. | Leave it on the host until a program has to run as a CIOS process. Then use the documented numbers. Do not invent an `ai` syscall layer. |

## Signed updates

An update is an `AIUP` header, a payload (opaque or `AIPK`), a CRC-32 of that payload, and an `AISG` Ed25519 trailer over the header and payload. `tools/mkupdate` writes it. The secret key stays outside the repository. See [`docs/contracts/signed-update.md`](../docs/contracts/signed-update.md).

None of the three projects write `AIUP`, `AIPK`, or `AISG`. SEAL native binaries, Reptilian `kernel.elf`, and ai-lang build manifests are language outputs. Ship a CIOS update by passing those bytes to `mkupdate`. Do not add a second package layout, a second signature trailer, or a copy of the signing key.

## OS work to stop

- Reptilian's roadmap items that reimplement interrupts, paging, a VFS, and a block device. CIOS already has those in `kernel/` and `arch/`.
- Treating the Reptilian JSON frame as a CIOS agent or telemetry protocol.
- A SEAL-specific syscall numbering or socket stack beside `syscall.h`.
- Turning the ai-lang manifest into a log file or an update package.
- A new on-disk observe ring, `telem_sample` dump, or agent envelope. 0.99.0 does not define those files.

## Financial arm

`contrib/finance` (`cios_finance` 0.1.0) is a host-side Python package. It does not change the kernel ABI, the signed-update layout, or the agent message. Telemetry is the journal text from `contrib/seal/cios_journal.py`: `TAG message`, at most 79 characters, with a `fin` prefix. Live trading stays off unless the config sets `mode: live` and `live_trading: true`, the environment sets `FINANCE_LIVE_TRADING=true`, and the caller passes a live order manager with `dry_run=False`. If any of those gates is closed, intents stay on the paper broker.

## This change

`contrib/seal/cios_journal.py` is the journal formatter. Reptilian, ai-lang, and cios_finance call it through their own modules. The kernel ABI is unchanged.

Recon, Ember Quest, and PlayEarn stay out. Admin scripts are still only the placeholder in [`README.md`](README.md).
