#include <stdint.h>

static const char *erc20_stub_template =
    "contract ERC20Stub {\n"
    "    string public name = 'CIOS Testnet Stub';\n"
    "    string public symbol = 'CST';\n"
    "    uint8 public decimals = 18;\n"
    "    uint256 public totalSupply = 0;\n"
    "    mapping(address => uint256) public balanceOf;\n"
    "    function mint(address to, uint256 amount) public {\n"
    "        balanceOf[to] += amount;\n"
    "        totalSupply += amount;\n"
    "    }\n"
    "}\n";

const char *cios_ai_lang_erc20_stub(void) {
    return erc20_stub_template;
}
