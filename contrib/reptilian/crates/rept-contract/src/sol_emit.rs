//! Minimal Solidity emission for the parity ERC-20 (X2).
//!
//! The rept-contract DSL cannot express an ERC-20 yet: state is `i64`
//! scalars only, functions take no parameters, and there are no
//! mappings or addresses. So this module is a *dedicated* emitter for
//! the shared ERC-20 shape defined in `parity/erc20/spec.json` — not a
//! general DSL-to-Solidity compiler (that is follow-up work, once the
//! DSL grows parameters, addresses, and mappings).
//!
//! The parity runner (`parity/run_parity.py`) regenerates this output
//! via the `emit_erc20` example, diffs it against the golden file, and
//! compares its ABI against the AI-lang and Skynet outputs, so any
//! drift from the shared spec fails loudly. The contract name is the
//! only parameter; everything else is fixed by the shared spec.

/// The ERC-20 body, with `ParityERC20` as the contract-name placeholder
/// (replaced by [`emit_erc20_solidity`]).
const ERC20_TEMPLATE: &str = r#"// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title ParityERC20
 * @notice ERC-20 token for the X2 cross-language parity corpus, as
 *         emitted by the Reptilian minimal Solidity emitter
 *         (rept-contract) from parity/erc20/spec.json.
 * @dev Paper/testnet only. No mainnet deployment.
 */
contract ParityERC20 {
    string public name;
    string public symbol;
    uint8 public constant decimals = 18;
    uint256 public totalSupply;
    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;

    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);

    error InsufficientBalance(address account, uint256 balance, uint256 needed);
    error InsufficientAllowance(address spender, uint256 allowance, uint256 needed);
    error ZeroAddress();

    constructor(string memory _name, string memory _symbol, uint256 _initialSupply) {
        name = _name;
        symbol = _symbol;
        totalSupply = _initialSupply;
        balanceOf[msg.sender] = _initialSupply;
        emit Transfer(address(0), msg.sender, _initialSupply);
    }

    function transfer(address to, uint256 value) public returns (bool) {
        if (to == address(0)) {
            revert ZeroAddress();
        }
        if (balanceOf[msg.sender] < value) {
            revert InsufficientBalance(msg.sender, balanceOf[msg.sender], value);
        }
        balanceOf[msg.sender] -= value;
        balanceOf[to] += value;
        emit Transfer(msg.sender, to, value);
        return true;
    }

    function approve(address spender, uint256 value) public returns (bool) {
        if (spender == address(0)) {
            revert ZeroAddress();
        }
        allowance[msg.sender][spender] = value;
        emit Approval(msg.sender, spender, value);
        return true;
    }

    function transferFrom(address from, address to, uint256 value) public returns (bool) {
        if (to == address(0)) {
            revert ZeroAddress();
        }
        if (allowance[from][msg.sender] < value) {
            revert InsufficientAllowance(msg.sender, allowance[from][msg.sender], value);
        }
        if (balanceOf[from] < value) {
            revert InsufficientBalance(from, balanceOf[from], value);
        }
        balanceOf[from] -= value;
        balanceOf[to] += value;
        allowance[from][msg.sender] -= value;
        emit Transfer(from, to, value);
        return true;
    }
}
"#;

/// Is `name` a valid Solidity contract identifier?
fn valid_contract_name(name: &str) -> bool {
    let mut chars = name.chars();
    match chars.next() {
        Some(c) if c.is_ascii_alphabetic() || c == '_' => {}
        _ => return false,
    }
    chars.all(|c| c.is_ascii_alphanumeric() || c == '_')
}

/// Emit the shared ERC-20 contract in Solidity for `name`.
///
/// The output ends with a single trailing newline. Returns an error
/// when `name` is not a valid Solidity contract identifier.
pub fn emit_erc20_solidity(name: &str) -> Result<String, String> {
    if !valid_contract_name(name) {
        return Err(format!("invalid contract name: {name:?}"));
    }
    Ok(ERC20_TEMPLATE.replace("ParityERC20", name))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn emits_named_contract() {
        let src = emit_erc20_solidity("ParityERC20").unwrap();
        assert!(src.contains("contract ParityERC20 {"));
        assert!(src.starts_with("// SPDX-License-Identifier: MIT\n"));
        assert!(src.contains("pragma solidity ^0.8.20;"));
        assert!(src.ends_with("}\n"));
        assert!(!src.ends_with("}\n\n"));
    }

    #[test]
    fn name_is_substituted_everywhere() {
        let src = emit_erc20_solidity("MyToken").unwrap();
        assert!(src.contains("contract MyToken {"));
        assert!(src.contains("@title MyToken"));
        assert!(!src.contains("ParityERC20"));
    }

    #[test]
    fn exposes_the_shared_erc20_interface() {
        let src = emit_erc20_solidity("ParityERC20").unwrap();
        for fragment in [
            "string public name;",
            "string public symbol;",
            "uint8 public constant decimals = 18;",
            "uint256 public totalSupply;",
            "mapping(address => uint256) public balanceOf;",
            "mapping(address => mapping(address => uint256)) public allowance;",
            "function transfer(address to, uint256 value)",
            "function approve(address spender, uint256 value)",
            "function transferFrom(address from, address to, uint256 value)",
            "event Transfer(address indexed from, address indexed to, uint256 value);",
            "event Approval(address indexed owner, address indexed spender, uint256 value);",
            "error InsufficientBalance(address account, uint256 balance, uint256 needed);",
            "error InsufficientAllowance(address spender, uint256 allowance, uint256 needed);",
            "error ZeroAddress();",
            "constructor(string memory _name, string memory _symbol, uint256 _initialSupply)",
        ] {
            assert!(src.contains(fragment), "missing interface fragment: {fragment}");
        }
    }

    #[test]
    fn output_is_clean() {
        let src = emit_erc20_solidity("ParityERC20").unwrap();
        assert!(!src.contains("TODO"));
        assert!(!src.contains("FIXME"));
        assert!(!src.contains("tx.origin"));
        assert!(!src.contains("selfdestruct"));
        assert!(!src.contains("delegatecall"));
        assert_eq!(src.matches('{').count(), src.matches('}').count());
        assert_eq!(src.matches('(').count(), src.matches(')').count());
    }

    #[test]
    fn rejects_invalid_names() {
        for bad in ["", "9Token", "My Token", "a-b", "a.b", "éclair"] {
            assert!(emit_erc20_solidity(bad).is_err(), "{bad:?} should be rejected");
        }
        assert!(emit_erc20_solidity("_Token9").is_ok());
    }
}
