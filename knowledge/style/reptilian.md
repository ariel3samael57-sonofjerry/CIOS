# Reptilian style and idioms

- Use the CIOS repo `contrib/reptilian` Rust workspace only. Do not import Drive Reptilian 1.6.2.
- Build and test with `cargo build --workspace` and `cargo test --workspace` once rustc/cargo are installed via the allowlisted toolchain.
- Crates already include `rept-fmt`, `rept-lsp`, `rept-cli`, lexer/parser/runtime. Extend those rather than starting over.
- Paper/testnet only. No mainnet or wallet crates.
