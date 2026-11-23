# ERC-20 shared behavior specification

The parity corpus verifies that the AI lang, Skynet, and Reptilian
ERC-20 outputs compile and expose the *same interface* (see
`golden/abi.json`). This document specifies the *behavior* that
interface must implement — the contract all three outputs are written
against, and the scenario list a future behavioral harness will run.

Status: **verified B1–B10**. The behavioral harness
(`behavior_test.py`, run with the py-evm venv at
`~/cios/opt/local-evm/venv`) deploys all three golden contracts on a
fresh in-process py-evm chain and runs scenarios B1–B10 against each:
all 30 checks pass and the observation traces are identical across
languages (run 2026-11-23). The earlier blocker is gone: job #251 only
ever committed an installer script and installed nothing on the host;
the working install is py-evm via eth-tester, the in-process EVM job
#147’s study recommended. One real divergence remains outside B1–B10:
probe X2 (see “Check order” below).

## State

| Item | Meaning |
|---|---|
| `name` / `symbol` | Token metadata, set once at deploy. |
| `decimals` | Constant `18`. |
| `totalSupply` | Tokens in existence. |
| `balanceOf[a]` | Balance of account `a`. |
| `allowance[o][s]` | Amount `s` may spend on behalf of `o`. |

## Behavior

### Deployment

`constructor(name, symbol, initialSupply)`:

- Sets `name`, `symbol`, `totalSupply = initialSupply`.
- Credits the deployer: `balanceOf[deployer] = initialSupply`.
- Emits `Transfer(0x0, deployer, initialSupply)`.

### `transfer(to, value)` — returns `true`

- Reverts `ZeroAddress()` if `to` is the zero address.
- Reverts `InsufficientBalance(msg.sender, balance, value)` if the
  caller's balance is below `value`.
- Otherwise moves `value` from caller to `to` and emits
  `Transfer(msg.sender, to, value)`.
- Transferring to self is a no-op on balances (still emits the event).
- Transferring `0` succeeds (still emits the event).

### `approve(spender, value)` — returns `true`

- Reverts `ZeroAddress()` if `spender` is the zero address.
- Otherwise sets `allowance[msg.sender][spender] = value` (overwrite,
  not additive) and emits `Approval(msg.sender, spender, value)`.
- Approving `0` revokes the allowance.

### `transferFrom(from, to, value)` — returns `true`

- Reverts `ZeroAddress()` if `to` is the zero address.
- Reverts `InsufficientAllowance(msg.sender, allowance, value)` if
  the caller's allowance from `from` is below `value`.
- Reverts `InsufficientBalance(from, balance, value)` if `from`'s
  balance is below `value`.
- Otherwise moves `value` from `from` to `to`, decreases
  `allowance[from][msg.sender]` by `value`, and emits
  `Transfer(from, to, value)`.
- Check order is allowance-then-balance (both must hold; either
  revert leaves all state unchanged).

Check order is otherwise unspecified by this document, and the
emitters disagree where it is unspecified: when `transferFrom` is
called with `to == 0` AND insufficient allowance, the AI lang output
reverts `InsufficientAllowance` (it spends allowance before checking
the destination) while the Skynet and Reptilian outputs revert
`ZeroAddress` (they check the destination first). Verified by probe
X2 in `behavior_test.py` (2026-11-23). Both leave all state unchanged;
the observable difference is only which error reverts. If a future
revision of this spec pins the order, X2 should be promoted to a
gated scenario.

## Invariants (hold after every successful call)

1. `sum(balanceOf) == totalSupply` (no tokens created or destroyed;
   there is no mint/burn in this spec).
2. No call changes state when it reverts.
3. Every state-changing call emits exactly the events listed above,
   and no others.

## Behavioral harness scenarios (follow-up)

The harness deploys each of the three golden contracts on a fresh
in-process py-evm chain and runs the same scenario script against
each, comparing observable results (return values, balances,
allowances, emitted events, revert reasons) across languages:

| # | Scenario | Expected |
|---|---|---|
| B1 | Deploy with supply 1,000 | deployer balance 1,000; totalSupply 1,000; one `Transfer(0x0, deployer, 1000)` |
| B2 | transfer 250 to B | A 750, B 250; `Transfer(A, B, 250)`; returns true |
| B3 | transfer 751 (over balance) | reverts `InsufficientBalance`; balances unchanged |
| B4 | transfer to zero address | reverts `ZeroAddress`; balances unchanged |
| B5 | transfer 0 to B | succeeds; balances unchanged; event emitted |
| B6 | approve C for 100, then C transferFrom A→D 60 | allowance 40; A 690, D 60; `Approval` + `Transfer` events |
| B7 | C transferFrom A→D 41 (over remaining allowance) | reverts `InsufficientAllowance`; state unchanged |
| B8 | approve C for 0 | allowance 0; `Approval(A, C, 0)` |
| B9 | transferFrom with allowance but insufficient balance | reverts `InsufficientBalance`; allowance unchanged |
| B10 | Full sweep: sum of all balances | equals totalSupply after every scenario above |

The harness is `parity/erc20/behavior_test.py` in this directory; it
reuses `spec.json` for the interface it drives (error selectors and
revert-argument decoding come from the spec) and exits non-zero on any
B-scenario failure or cross-language mismatch. Run it with the local
EVM venv: `~/cios/opt/local-evm/venv/bin/python
parity/erc20/behavior_test.py` (see `~/cios/opt/local-evm/README.md`).
Extra probes X1/X2 run after B10 and are reported, not gated: they
probe check-order edge cases this spec leaves unspecified.
