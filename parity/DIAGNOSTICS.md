# Shared diagnostic format (X2)

Every CIOS language's check/lint paths emit diagnostics in one shape,
so editor tooling, the parity runner, and the future LSP hub can parse
them uniformly instead of scraping a different format per language.

## The shape

```
file:line:col: CODE: message
file: CODE: message
```

- `file` — the source file, as given on the command line (relative
  paths stay relative).
- `line`, `col` — 1-based line and character column. Omit both (the
  second form) when the tool has no source position for the finding;
  never emit a fabricated position.
- `CODE` — an uppercase alphanumeric token, namespaced per language
  (see registries below). The code is stable: tooling may key on it.
- `message` — free text, one line, no trailing punctuation rule.
  Context the tool cannot express as a position (e.g. Reptilian's
  enclosing scope) goes at the front of the message:
  `file: REP1001: fn foo: let 'x' is never used`.

Severity is **not** part of the one-line shape: it lives in each
tool's own structures (and in the code registries, which note the
severity each code carries). A parser that needs severity maps the
code through the registry.

One diagnostic per line, on stderr for errors (linters that report to
stdout keep doing so; the shape is what matters, not the stream).
Summary lines (`file: 2 error(s), 1 warning(s)`) are not diagnostics
and keep their own format.

## Registries

### AI lang — `AI`, `TS`

Already conformant (A2). The compiler renders this shape in text
mode (`aic --diagnostics=text`); the default JSON mode carries the
same fields. The C linter prints this shape natively.

| Code | Meaning |
|---|---|
| `AI0001`–`AI0003` | Lexer: unexpected token, unterminated string, invalid number |
| `AI0010`–`AI0013` | Parser: expected type, nullable without mark, bad assignment target, symbolic logical (`&&`/`\|\|`) |
| `AI0020`–`AI0027` | Checker: `infer` target/effect, unknown effect/stdlib fn, literal target, IO effect, schema, invalid main |
| `AI0030`–`AI0033` | Typecheck failed, for-not-iterable, type mismatch, module not found |
| `AI0099` | Internal / generic (linter fallback) |
| `TSxxxx` | TypeScript compiler diagnostics, passed through with their own codes |

### Skynet — `SKY`

| Code | Severity | Meaning |
|---|---|---|
| `SKY1000` | error | Static check failed (generic; `skynet check`). Finer-grained checker codes are follow-up — the checker raises one error type from ~77 sites, so per-kind codes need a classification pass first. |
| `SKY1001` | error | `skynet check`: file not found / cannot be read |
| `SKY2001` | warning | Linter: trailing whitespace |
| `SKY2002` | warning | Linter: tab character |
| `SKY2003` | warning | Linter: line over 120 chars |
| `SKY2004` | warning | Linter: unbalanced parentheses |
| `SKY2005` | warning | Linter: missing shebang or module declaration |

Converted: `skynet check` (`CheckIssue.format`, `checker.main`),
the standalone linter (`linter.py`). Not converted (follow-up):
`SkynetError.format` — the runtime/parse error shape (`error: msg
at file:line:col`), used by the interpreter, REPL, and codegen;
converting it touches every error display path and its tests.

### Solidity pattern linter — `SOL`

The shared linter for generated Solidity
(`skynet.web3.pattern_lint`, used by both emitters' review gates and
by `static_check`). Findings render via `Finding.format(filename)`;
the linter itself has no CLI, so the shape is consumed by callers
(the parity runner, the emitters' review output).

| Code | Severity | Rule |
|---|---|---|
| `SOL1101` | high | `tx-origin` |
| `SOL1102` | high | `selfdestruct` |
| `SOL1103` | high | `delegatecall` |
| `SOL1201` | medium | `block-timestamp` |
| `SOL1202` | medium | `unchecked-block` |
| `SOL1203` | medium | `call-value-no-guard` |
| `SOL1301` | low | `missing-spdx` |
| `SOL1302` | medium | `missing-pragma` |
| `SOL1303` | low | `todo-marker` |
| `SOL1400` | varies | `slither:*` (Slither detector findings, via `static_check`) |
| `SOL1000` | varies | Unknown rule (fallback) |

Column is always `1`: the pattern linter tracks lines, not columns.

Note: `sol_emit_aigen.generate()`'s `GenerationError.issues` keep
their legacy `<generated>:line [rule] message` shape, because a test
pins the rule slug in the issue string. The same findings render in
the shared shape through `Finding.format()`; unifying the
`GenerationError` strings is a small follow-up once that test is
updated. The AI lang `sol-emit-aigen` review output already uses the
shared shape.

### Reptilian — `REP`

The AST carries no source spans, so Reptilian findings use the
position-less form (`file: CODE: message`), with the enclosing scope
folded into the message when the linter has one. Adding spans to the
AST (so `rept lint`/`rept check` can emit line:col) is follow-up
work in the parser.

| Code | Severity | Meaning |
|---|---|---|
| `REP1000` | varies | Unknown lint rule (fallback) |
| `REP1001` | warning | `unused-let` |
| `REP1002` | warning | `unused-param` |
| `REP1003` | warning | `unused-loop-var` |
| `REP1004` | warning | `shadowed-binding` |
| `REP1005` | warning | `empty-fn` |
| `REP1006` | warning | `empty-handler` |
| `REP1007` | warning | `unreachable-after-return` |
| `REP1008` | warning | `constant-condition` |
| `REP1009` | warning | `unused-fn` |
| `REP1010` | warning | `untyped-fn` (strict only) |
| `REP2001` | error | `rept check`: type error |
| `REP2002` | error | `rept check`: borrow/ownership error |
| `REP2003` | error | `rept check`: manual-memory error |
| `REP2004` | error | `rept check`: arena error |
| `REP2005` | error | `rept check`: tensor error |
| `REP2010` | error | `rept check --strict`: strict-gate failure |

Converted: `rept lint` (findings), `rept check` (checker errors and
strict-gate failures). Not converted (follow-up): lexer/parser
errors surfaced through `main.rs` (`error: {e}`), `rept run` /
`rept build` / `rept kernel` failures, and the LSP server.

### External tools — `SOLC`

| Code | Meaning |
|---|---|
| `SOLC` | solc compile errors, normalized by the parity runner from solc's `Error: … --> file:line:col:` layout into the shared shape. |

## Adding a code

1. Pick the next number in the language's range; do not reuse a
   retired code.
2. Add it to the table above with severity and meaning.
3. Emit exactly `file:line:col: CODE: message` (or the
   position-less form when the tool has no position).
4. Add a test that asserts the rendered line.
