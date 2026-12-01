// ERC-20 spec in AI Lang DSL form, for sol-emit-aigen.
//
// The shared source of truth is parity/erc20/spec.json; this file is the
// DSL rendering the AI lang emitter consumes. The parity runner drives
// sol-emit-aigen's parse/prompt/extract/review path with a pinned model
// reply (pinned/ailang_generation.txt) so regeneration is deterministic.
//
// NOTE: the DSL parser in sol-emit-aigen only captures scalar state
// variables and function signatures; the balanceOf/allowance mappings
// are listed below as comments so they still reach the generation
// prompt, and are defined normatively in spec.json.
contract ParityERC20 {
    string public name;
    string public symbol;
    uint8 public decimals;
    uint256 public totalSupply;

    // mapping(address => uint256) public balanceOf;
    // mapping(address => mapping(address => uint256)) public allowance;

    function transfer(address to, uint256 value) external {
    }

    function approve(address spender, uint256 value) external {
    }

    function transferFrom(address from, address to, uint256 value) external {
    }
}
