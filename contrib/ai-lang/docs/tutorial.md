# Tutorial: from DSL to a compiled test-contract on the local chain

A complete Counter contract, from an AI Lang DSL file to Solidity to a
deployed contract on a local chain — using only repo tooling. Short
version: write the DSL, generate with `sol-emit-aigen`, compile with
`solc`, deploy to a local Anvil chain with the Skynet Sepolia deploy
tooling. Every step below was run on the Ubuntu worker (2026-11-28);
where a step needs a tool the worker does not have yet, the install is
called out instead of assumed.

## Hard rules (read first)

- Local chain or Sepolia testnet only. Never mainnet, never real
  wallets, never real keys or wallet backups.
- Nothing financial is automated without Ariel. Faucet funding is
  manual (ask Ariel).
- Ephemeral test keys are chmod 600 and never committed. Anvil's dev
  accounts are well-known test keys — never use them anywhere real.

## Prerequisites

- This repo, checked out (the commands below run from its root).
- Python 3 (stdlib only for the Skynet side).
- The on-demand llm CLI at `~/cios/bin/llm` (local Llama-3.2-3B;
  a mid/large model gives better contracts — see step 3).
- `solc` (Solidity compiler). Not installed on the worker yet:
  install it first, e.g. `sudo apt install solc`, or via
  `pip install py-solc-x` and `solcx.install_solc("0.8.20")`.
  Check with `solc --version`.
- Foundry's `anvil` (local chain). Not installed on the worker yet:
  `curl -L https://foundry.paradigm.xyz | bash`, then `foundryup`.
  Check with `anvil --version`.

## Step 1 — Write the DSL

Save this as `counter.dsl` (anywhere; the examples below use `/tmp/tut`):

```solidity
contract Counter {
    uint256 public count;

    function increment() public {
        count = count + 1;
    }

    function get() public returns (uint256) {
        return count;
    }
}
```

This is the DSL `sol-emit-aigen` parses: a contract name, `public`
state variables, and functions with visibility. The emitter reads the
name, state vars, and function signatures out of it and asks the model
to write the full contract.

## Step 2 — Preview the prompt (no model needed)

```sh
cd contrib/ai-lang
python3 sol-emit-aigen --prompt-only /tmp/tut/counter.dsl
```

Output:

```text
Write a complete Solidity contract named Counter.
Rules: start with // SPDX-License-Identifier: MIT, then pragma solidity ^0.8.0;
implement every function fully (no TODO placeholders, no empty bodies);
use msg.sender for authorization (never tx.origin);
check the return value of every low-level call;
output only the Solidity code, no explanations.

Contract specification (AI Lang DSL):
contract Counter {
    ...
}
```

`--prompt-only` prints the prompt and exits — useful to check what
the model will be asked before spending a generation on it.

## Step 3 — Generate the contract

```sh
python3 sol-emit-aigen /tmp/tut/counter.dsl /tmp/tut/Counter.sol
```

The prompt goes to the llm CLI (`~/cios/bin/llm`, 1024 tokens, 600 s
timeout). Before anything is written, the reply is **reviewed**:
structural checks (SPDX, pragma, contract name, balanced delimiters,
no TODO placeholders) plus the shared pattern linter (no `tx.origin`,
no `selfdestruct`/`delegatecall`, …). A review failure refuses to
write the file. On the worker this took ~40 s and printed:

```text
sol-emit-aigen: review passed; wrote /tmp/tut/Counter.sol
```

What the local 3B model produced (verbatim):

```solidity
// SPDX-License-Identifier: MIT

pragma solidity ^0.8.0;

contract Counter {
    uint256 public count;

    function increment() public {
        count = uint256(uint256(count) + 1);
    }

    function get() public returns (uint256 memory) {
        uint256 result = count;
        assembly {
            result := count
        }
        return result;
    }
}
```

It passes review — but **review is not a compile**. Read the output:
`returns (uint256 memory)` is not valid Solidity (value types take no
data location), and the `assembly` block cannot read a state variable
that way. Fix `get()` by hand before compiling:

```solidity
    function get() public returns (uint256) {
        return count;
    }
```

Two lessons worth keeping: the review catches security/shape problems,
the compiler catches the rest, and a human still reads the output. A
mid/large model (`CIOS_LLM_MODEL`) writes cleaner contracts; the
script's own docs say so.

## Step 4 — Compile it

```sh
solc --bin --abi /tmp/tut/Counter.sol
```

This writes `Counter.bin` (creation bytecode, hex without the `0x`
prefix) and `Counter.abi` next to the source. If `solc` reports
errors, fix the contract and re-run — the emitter's review passing
does not mean the code compiles.

## Step 5 — Deploy to the local chain

Start Anvil with Sepolia's chain id. This is deliberate: the repo's
deploy tooling refuses any endpoint that is not Sepolia (11155111),
and a local Anvil is localhost-only with fake ETH — so running it as
chain 11155111 lets the same guarded code deploy locally. Never point
this at a real network.

```sh
anvil --chain-id 11155111
```

In a second terminal, deploy with the Skynet tooling
(`lang/skynet/skynet/web3/deploy.py`, job #316). Anvil's account #0
(`0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266`) is funded with fake ETH
and unlocked by default — that is the deployer here:

```python
import urllib.request
from skynet.web3.deploy import SepoliaDeployer, build_deployment_tx
from skynet.web3.rpc import JsonRpcClient

def transport(url, data, timeout):
    req = urllib.request.Request(url, data=data,
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()

client = JsonRpcClient("http://127.0.0.1:8545", transport)
deployer = SepoliaDeployer(client)
bytecode = "0x" + open("/tmp/tut/Counter.bin").read().strip()
tx = build_deployment_tx(
    deployer="0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266",
    bytecode=bytecode, gas_limit=1_000_000,
    max_fee_per_gas=20_000_000_000, max_priority_fee_per_gas=1_000_000_000,
    nonce=0)
tx_hash = deployer.deploy(tx)
print("deployed:", tx_hash)
receipt = deployer.get_receipt(tx_hash)
print("contract:", receipt["contractAddress"])
```

`deployer.deploy()` first asks the endpoint for `eth_chainId` and
refuses to send if it is not Sepolia — if Anvil was started without
`--chain-id 11155111` you get `DeployError: refusing chain id ...`
and nothing is sent. That refusal is the safety guard working; do not
bypass it. `get_receipt()` returns `None` while the transaction is
pending (Anvil mines instantly, so it is usually already mined).

The same code deploys to Sepolia proper: point the client at a public
Sepolia RPC URL instead of localhost, fund the deployer from the
faucet (manual, ask Ariel), and use that account's real nonce.

## Step 6 — Verify it is there

```python
import subprocess
from skynet.web3.rpc import JsonRpcClient
# ... same transport/client as step 5 ...
print(client.get_balance("0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"))
selector = "0x" + subprocess.check_output(
    ["cast", "sig", "get()"], text=True).strip()
print(client.eth_call(receipt["contractAddress"], selector))  # get()
```

`get_balance` drops by the deployment gas cost, and `eth_call` to
`get()` returns the counter, `0x0` before any `increment()`. (`cast`
ships with Foundry, installed for Anvil in Prerequisites.) If either
call fails, check the contract address from step 5 and that Anvil is
still running.

## Troubleshooting

- `sol-emit-aigen: ... failed review` — read the listed issues; the
  usual fixes are a missing SPDX/pragma line or a TODO the model left
  in. Re-run the generation (or fix the `.sol` by hand and re-check
  it with `validate_output` / `lint_source`).
- `llm: command not found` — the llm CLI lives at `~/cios/bin/llm`
  on the worker; `SKYNET_LLM_BIN` overrides it.
- `solc: command not found` / `anvil: command not found` — see
  Prerequisites; neither is installed on the worker yet.
- `DeployError: refusing chain id` — the endpoint is not Sepolia.
  Against Anvil, restart it with `--chain-id 11155111`. Against a
  public endpoint, check the URL — never override the guard.
- `DeployError: unexpected transaction hash` — the endpoint answered
  but not with a tx hash; check Anvil's log for the failed send.

## Where the pieces live

- DSL → prompt → review → `.sol`: `contrib/ai-lang/sol-emit-aigen`
  (the only supported Solidity emitter; the old template-only
  `sol-emit` was retired — it emitted TODO stubs as function bodies).
- Generator core + review checks: `lang/skynet/skynet/web3/sol_emit_aigen.py`
  (coverage tool: `lang/skynet/skynet/web3/coverage.py`).
- Pattern linter: `lang/skynet/skynet/web3/pattern_lint.py`.
- Read-only RPC client: `lang/skynet/skynet/web3/rpc.py`.
- Sepolia deploy tooling: `lang/skynet/skynet/web3/deploy.py`.
- Contract templates (ERC-20/721/1155, …): `contrib/ai-lang/templates/`.
- This tutorial: `contrib/ai-lang/docs/tutorial.md`.
