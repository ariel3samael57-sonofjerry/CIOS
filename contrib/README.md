# CIOS hub — related projects

SEAL, Reptilian, and ai-lang are source snapshots in this tree. They are not part of the kernel build, and this import does not rewrite them into the kernel. Each project should build against the CIOS contracts below instead of duplicating operating-system work.

The notes in [`docs/contracts/`](../docs/contracts/README.md) describe what 0.99.0 implements. Gaps there are marked unknown. Do not invent a second userland ABI, update package, agent message, or telemetry log inside these projects.

## Contracts

| Contract | File |
|----------|------|
| Shared userland ABI | [`docs/contracts/userland-abi.md`](../docs/contracts/userland-abi.md) |
| Signed update format | [`docs/contracts/signed-update.md`](../docs/contracts/signed-update.md) |
| Agent message format | [`docs/contracts/agent-message.md`](../docs/contracts/agent-message.md) |
| Telemetry log format | [`docs/contracts/telemetry-log.md`](../docs/contracts/telemetry-log.md) |

Update packages are signed with Ed25519 over the whole package. The secret key stays outside this repository. See [`docs/SIGNING-FOLLOWUP.md`](../docs/SIGNING-FOLLOWUP.md).

What each snapshot already does, and the first journal hook, are in [`CONTRACTS.md`](CONTRACTS.md).

## Imported snapshots

| Path | Snapshot |
|------|----------|
| `contrib/seal/` | SEAL 3.5.0 compiler, standard library, examples, and docs. Run `python3 sealc.py`. |
| `contrib/reptilian/` | Reptilian v1.0 ("First Breath") Cargo workspace, examples, and docs. |
| `contrib/ai-lang/` | ai language v0.1.1: parser, TypeScript transpiler, tests, and benchmark. |
| `contrib/finance/` | cios_finance 0.1.0: merged Kraken Alpha 13.0 + GlobalQuantSystem V1–V4 + NeoCortex V3. Paper by default. `python -m cios_finance preflight`. |

Compiler bytecode (`__pycache__`) and ai-lang scratch output (`.tmp-tests/`) were left out. They are build debris, not project source. Each project's own files are otherwise unchanged. ai-lang's `.gitignore` also skips `benchmark/*.ts` and the example `.ts` / `.build.json` outputs; those files came with the snapshot, so this import keeps them.

## Not in this import

Ember Quest and PlayEarn stay in their own repositories.

Recon is not imported here. It may later merge into SEAL or be archived.

Admin scripts were not in the snapshot. When a source drop exists, add it under `contrib/admin-scripts`. This sentence is only a placeholder; no admin-script code is included.
