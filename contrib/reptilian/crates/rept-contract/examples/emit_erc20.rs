//! Print the parity ERC-20 contract in Solidity to stdout.
//!
//! Used by the X2 parity runner (`parity/run_parity.py`) to regenerate
//! Reptilian's output; see `rept_contract::emit_erc20_solidity`.
//!
//! Usage: cargo run -q -p rept-contract --example emit_erc20 -- [ContractName]

fn main() {
    let name = std::env::args().nth(1).unwrap_or_else(|| "ParityERC20".to_string());
    match rept_contract::emit_erc20_solidity(&name) {
        Ok(src) => print!("{src}"),
        Err(e) => {
            eprintln!("emit_erc20: {e}");
            std::process::exit(1);
        }
    }
}
