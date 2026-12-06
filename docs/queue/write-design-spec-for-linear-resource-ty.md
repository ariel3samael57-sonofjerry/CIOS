# Design spec: linear resource types for testnet SC contracts

<!-- queue job #2332 (paper design only, no deployment, testnet only). Written by Grok direct against the source on main: contrib/reptilian/crates/rept-contract (parser.rs, compiler.rs, runtime.rs, sol_emit.rs) and rept-own (place.rs, check.rs). Roadmap reference: docs/language_roadmap.md item 4 ("Move-like linear resource types ... so tokens cannot be silently copied or dropped"). -->

## 1. Where we start (facts from the source)

The Reptilian 1.4 contract DSL (`rept-contract`) is a small, deterministic, **stack-oriented** language that compiles to RVM1 bytecode:

- **State.** `state NAME: i64 = INIT;`. `StateDecl` has only `name` and `initial: i64`, so every state cell is a plain integer.
- **Functions.** `public|private fn NAME() -> i64 { ... }`. The parser rejects any parameter or return type other than `i64` (`UnsupportedSignature`).
- **Instructions** (`InstructionDecl`): `Push(i64)`, `Load(name)`, `Store(name)`, `Add`, `Sub`, `Mul`, `Div`, `Equal`, `LessThan`, `Dup`, `Drop`, `Emit(event)`, `Halt`.
- **No control flow.** There are no jumps or branches, so every function body is straight-line code.
- **Runtime.** `ContractInstance::deploy` and `call(fn, external, gas_limit)`. Private functions are refused externally (`ContractError::PrivateFunction`).
- **Solidity.** `sol_emit::emit_erc20_solidity` emits an ERC-20 template.

The problem in one line: `Dup` and `Drop` are exactly the "copy" and "discard" operations that a token value must never undergo. `Load balance; Dup; Store a; Store b` duplicates a balance today, and nothing type-checks it.

`rept-own` already contains a borrow checker for general Reptilian code. It has `PlaceState { Owned, Borrowed{count}, Moved }`, per-place tracking and use-after-move detection. This design reuses those states and that vocabulary for contracts.

## 2. Goals and non-goals

**Goals:**
1. A declared resource value cannot be copied (`Dup`), discarded (`Drop`), or left unaccounted for at `Halt`.
2. Conservation is checkable at compile time: every unit that enters a function either leaves it in a state cell or is returned.
3. Checking is fully static. RVM1 bytecode and gas costs stay unchanged, so this is zero-cost at runtime.
4. Contracts without resources compile byte-for-byte as before.

**Non-goals:** mainnet, real keys, deployment, generic resource polymorphism, and cross-contract resource transfer. Cross-contract transfer needs host calls, which `rept-contract` deliberately does not have.

## 3. Surface syntax (additive)

```text
contract Vault {
    resource Coin;                    // declares a linear kind (i64-backed)
    state supply: Coin = 1000;        // resource-typed state cell
    state reserve: Coin = 0;
    state fee_bps: i64 = 30;          // plain cells are unchanged

    public fn sweep() -> i64 {
        load supply;                  // moves Coin out: supply is Moved
        split 100;                    // Coin(n) -> Coin(n-100), Coin(100)
        store reserve;                // reserve must be Moved or empty: see 4.3
        store supply;                 // supply is Owned again
        push 1;
        halt;                         // check: all Coin cells Owned, no Coin on stack
    }
}
```

**New tokens and instructions:**
- `resource NAME;` (a declaration)
- `split N` (a literal amount)
- `merge`, which combines two Coins of the same kind into one
- `value`, which reads the amount as a plain `i64` without consuming the resource. It is a borrow, so it pushes a plain copy of the number and the resource stays on the stack.

These all lower to existing RVM1 ops (`Push`, `Sub`, `Add`, `Dup` on the underlying i64). The linear discipline exists only in the checker.

## 4. Checker rules (a new pass in `rept-contract/src/compiler.rs`, before encoding)

Because bodies are straight-line, the checker is a single abstract interpretation over an **abstract stack** of slots. Each slot is either `Plain` or `Res(kind)`. A **cell table** maps each resource state cell to `Owned` or `Moved`, reusing the `PlaceState` names from rept-own.

### 4.1 Instruction rules

| Instruction | Precondition | Effect |
|---|---|---|
| `Push n` | none | push `Plain` |
| `Load c` (plain cell) | none | push `Plain` |
| `Load c` (resource cell) | `cells[c] == Owned` | push `Res(k)`; `cells[c] = Moved` |
| `Store c` (plain cell) | top is `Plain` | pop |
| `Store c` (resource cell) | top is `Res(k)` and `cells[c] == Moved` | pop; `cells[c] = Owned` |
| `Add/Sub/Mul/Div/Equal/LessThan` | both operands `Plain` | pop 2, push `Plain` |
| `Dup` | top is `Plain` | push `Plain`. **On `Res`, error E-COPY.** |
| `Drop` | top is `Plain` | pop. **On `Res`, error E-DROP.** |
| `split N` | top is `Res(k)` | pop, push `Res(k)` then `Res(k)` (remainder below, the N part on top) |
| `merge` | top two are `Res(k)` of the same `k` | pop 2, push `Res(k)` |
| `value` | top is `Res(k)` | push `Plain` (the resource stays) |
| `Emit e` | none | no stack effect (unchanged) |
| `Halt` | see 4.2 | none |

### 4.2 Function exit (at `Halt`)

- Every resource cell must be `Owned`. Otherwise error **E-LEAK** ("value moved out of `c` and never stored back").
- No `Res` slot may remain on the stack. Otherwise **E-LEAK**. The function return type stays `i64`, so a resource can't be returned in v1.

### 4.3 Store into an Owned cell

Storing a resource into a cell that is still `Owned` would overwrite, and so destroy, its current value. That is an implicit drop, so it is error **E-OVERWRITE**. To add to a cell, write `load c; merge; store c`.

### 4.4 Runtime-only failure: `split N` with `N > amount`

This is the only rule the checker can't decide statically, because amounts are runtime values. The lowered code must check `amount >= N` and halt with a revert error (proposed `ContractError::InsufficientResource`) before subtracting. That keeps conservation exact: a failed split changes nothing.

### 4.5 Errors

| Code | Message template |
|---|---|
| E-COPY | `cannot Dup a resource of kind {k} at {fn}:{ip}` |
| E-DROP | `cannot Drop a resource of kind {k} at {fn}:{ip}` |
| E-LEAK | `resource {k} not stored back before Halt in {fn} (cell {c} / stack depth {d})` |
| E-OVERWRITE | `store into owned resource cell {c} would destroy its value` |
| E-KIND | `merge of different kinds {k1} and {k2}` or `arithmetic on a resource` |

## 5. Why this is enough for conservation

Ignoring the runtime-checked `split` guard, every rule either moves a `Res` between the stack and a cell, or preserves the total of a kind: `split` and `merge` keep the sum of the amounts. No rule creates or destroys a `Res` except initial state values, which are fixed at deploy. So for each kind, the sum over its cells is invariant across every successful call. That is the property we want testnet ERC-20-style contracts to have by construction.

## 6. Solidity emission

`sol_emit` keeps emitting `uint256` storage for resource cells. The checker guarantees conservation in the DSL. In addition, the emitter adds a debug-build `assert(sum_of_kind == INITIAL_SUPPLY)` at the end of each public function, which is testnet only and costs gas, so it stays off by default. It is a cross-check, not the mechanism.

## 7. Test plan (host, `cargo test -p rept-contract`)

1. The existing `Counter` tests pass unchanged (goal 4).
2. `sweep()` above compiles, and after a call `supply + reserve == 1000`.
3. Each error code has a minimal failing source: `load supply; dup; …` (E-COPY), `load supply; drop; …` (E-DROP), `load supply; push 1; halt` (E-LEAK), `load supply; store reserve` while reserve is Owned (E-OVERWRITE), and `load supply; push 1; add` (E-KIND).
4. Runtime: `split 2000` on supply 1000 returns `InsufficientResource`, and the state snapshot is unchanged.
5. Property test: random straight-line programs that pass the checker always preserve the per-kind sum.

## 8. Rollout (paper → testnet)

1. Parser and AST: add `resource` and `split`/`merge`/`value`, behind a `resources` feature flag.
2. The checker pass plus the tests in part 7.
3. The runtime guard for `split`.
4. Solidity debug asserts. Testnet (Sepolia) compile-only parity against `parity/erc20/golden/reptilian.sol`.

Every step is paper or testnet only. No keys, no deploy, no mainnet.

## 9. Open questions

- Should a resource be returnable once functions get non-`i64` returns? That would mean extending `UnsupportedSignature`.
- `rept-own` checks the general Reptilian AST. Should the contract checker live there, sharing `PlaceState`, or stay inside `rept-contract`? Keeping it in `rept-contract` keeps that crate free of new dependencies.
- Branching: if jumps are ever added, the checker needs per-path stacks joined at merge points, and the cell states must agree on all incoming paths.
