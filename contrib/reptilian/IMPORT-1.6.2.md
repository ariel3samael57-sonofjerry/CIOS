# Reptilian 1.6.2 import provenance

- Source archive: `Reptilian_1.6.2_peer_manager.zip`
  sha256 `01040c5bcff4556b67b0455d4f5df19ec4ce9dc21deef7b29bc12a86dff4f27a`
  (189 files, 21 crates; zip VERSION file reads 1.6.0, stale).
- This tree (contrib/reptilian) is the 1.6.2 line as reconciled on
  2026-12-01 (PRs #172-#175, #189, #191): 22 crates, workspace version
  1.6.2, plus later CIOS work (rept-lint, sol_emit, journal hook).
- Equivalence check 2026-12-05: every zip source file is represented
  here. The zip crates/rept-wire/src/{client,server,value_codec}.rs
  live here as crates/rept-runtime/src/wire_{client,server,codec}.rs
  (same content modulo line endings/module paths); importing the zip
  wholesale would regress the reconciled tree, so no source overwrite
  was performed.
- Tree inspection 2026-12-05: no binaries, no shell scripts, no git
  hooks in the source archive. Only build script is
  crates/rept-native/build.rs (cc::Build over csrc/*.c, present here
  in extended form with boot.c/boot.S).
- Tests: `cargo test --workspace` runs in CI (build.yml job
  reptilian_cargo_test). Recorded baseline: 179 passed, 0 failed
  (2026-12-01, main 6c75613).
