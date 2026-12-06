## Reptilian web3/stdlib examples

Offline testnet only. No keys, no mainnet.

std example:
use reptilian::stdlib::web3;
let c = web3::contract("Sepolia");

generated contract:
// simple ERC20 stub for test_vectors
contract Token { function mint() {} }
