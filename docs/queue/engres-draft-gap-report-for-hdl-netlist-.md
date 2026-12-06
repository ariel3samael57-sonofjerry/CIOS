# ENGRES: gap report for HDL netlist export from SEAL

<!-- queue job #2651. Written by Grok direct from main. Every finding was checked on the server: each .seal file with `python3 contrib/seal/sealc.py check <file>`, each .c file with `cc -std=c11 -Wall -Wextra -fsyntax-only <file>`, and `grep` across the repo. Paper/testnet research only. -->

Short answer: **SEAL cannot export a netlist today.** The real SEAL toolchain (`contrib/seal`: lexer, parser, interpreter, C backend `cgen.py`, `sealc.py`) has no HDL, netlist or Verilog code at all. HDL-looking files exist in other folders, but none is wired into `sealc`, the Makefile, or a test, and most do not parse or compile. Many queue jobs on this topic are marked done or ready-for-pr without producing a working path.

## 1. What exists on main

| File | Size | State (checked) |
|---|---|---|
| `seal/hdl_gate_sim.seal` | 4 lines | does not parse: `sealc: 4:1: error: expected ;, got }`. Also uses type `u1`, which SEAL does not have (integer types are `i8`..`i64`, `u8`..`u64`, `isize`, `usize`, `Int`) |
| `seal/circuit.seal`, `seal/circuit_sim.seal` | 4 and 8 lines | do not parse (`expected ;, got }`) |
| `seal/rc_circuit.seal` | 9 lines | does not parse (`unexpected character '#'`) |
| `seal/stdlib/resistor_network.seal` | 5 lines | does not parse (`unexpected character '?'`) |
| `seal/stdlib/netlist.c` | 45 lines | compiles with 2 unused-variable warnings. After `seal_netlist_init`, `seal_netlist_add_cell` always returns -2 unless the caller fills `cells` and `cell_cap` by hand: there is no growth path. It stores cell names and pin-name arrays only: no nets, no gate types, no output or writer |
| `cios/kernel/seal/spice_simulator.c` | 51 lines | does not compile: `seal.h` and `netlist.h` do not exist, and it calls `netlist.is_valid()`, which is C++ syntax |
| `skynet/hdl/sim.c` | 91 lines | compiles cleanly. A gate evaluator over `uint32_t` signals (AND, OR, XOR, NOT, NAND, NOR, XNOR, BUF). It is a simulator, not an exporter, and it is Skynet-side. Note: NOT/NAND/NOR/XNOR use `~`, which flips all 32 bits, so with 0/1 signals `NOT 0` gives `0xFFFFFFFF` |
| `skynet/kernel/hdl_gate.c` | 56 lines | compiles cleanly; gate table plus a 2-input `hdl_gate_eval` |
| `ai_lang/hdl_netlist.c`, `ai-lang/hdl_netlist.c`, `ai-lang/hdl_netlist_emitter.c`, `src/hdl_netlist.c` | 3 to 6 lines each | empty stubs: each body is only `(void)` casts or `return 0`; four separate copies of the same idea in three folders |

None of these files appears in the top-level `Makefile`. `grep -i verilog` finds only one prose doc, `docs/queue/draft-hdl-gate-level-netlist-emitter-spe.md` (job #1596), which describes a Verilog/VHDL emitter that was never built.

## 2. Gaps, in the order they block export

1. **No bit or bit-vector type in SEAL.** A netlist needs 1-bit wires and fixed-width buses. SEAL's smallest integer is `u8`/`i8`. Job #997 ("SEAL bit-vector types and netlist IR v1") is marked done, but no such type is in `contrib/seal/interp.py` or `parser.py`.
2. **No netlist IR in the real toolchain.** There is no data structure for cells, ports and nets in `contrib/seal`. The only IR-like code, `seal/stdlib/netlist.c`, is outside the toolchain and cannot hold nets.
3. **No lowering from SEAL to gates.** Nothing maps SEAL expressions (`&`, `|`, `^`, `!`, `if`) to gate cells. This is the core of an exporter.
4. **No writer.** No code writes Verilog, BLIF, EDIF or any text netlist format.
5. **No tests.** `contrib/seal/tests` has nothing for HDL; the host gate cannot catch a regression because there is nothing to run.
6. **Broken example sources.** The `.seal` files in part 1 fail to parse, so they cannot serve as fixtures without being rewritten.

## 3. Duplicate and stale queue work

The queue holds many jobs on this one topic. Examples from `queue.db`:

- Marked done with no PR or no working code: #997, #1003 ("netlist parser, DRC-lite, Verilog emitter, logic simulator"), #1103.
- AI-lang netlist-emitter jobs (done, ready-for-pr, review or pending): #1478, #1528, #1574, #1596, #1802, #1855, #1908, #2021, #2265, #2330, #2390, #2421, #2448, #2627, #2701.
- SEAL side, still pending: #2677 (emitter stub), this job #2651.

Suggest closing #2627 and #2701 as duplicates, and holding #2677 until the slices below exist, so it is not done as one more stub.

## 4. Smallest real path

Each slice should be testable on its own, inside `contrib/seal`, with tests in `contrib/seal/tests`:

1. **IR + writer (no language changes).** A Python module with `Netlist`, `Cell(type, inputs, output)`, `Net`, and a writer for structural Verilog using only `and`/`or`/`xor`/`not`/`buf` primitives. Test: build a half adder by hand, check the exact text.
2. **Lowering for one function.** Take a SEAL `fn` whose parameters and return are `Bool`, using only `&&`, `||`, `!`, `&`, `|`, `!=` (as XOR) and `let`. `^` cannot be used: on `Bool` it fails with `operator ^ requires integer operands` (checked), and lower it to the IR. Reject anything else with a clear `SealError`. Test: run the same function in the interpreter for every input combination and compare with a simulation of the lowered netlist.
3. **`sealc hdl FILE --fn NAME -o out.v`** wiring the two slices together.
4. Later: bit-vectors (gap 1), registers and clocks, then more output formats.

Slice 1 and 2 need no new SEAL syntax, so they do not conflict with other SEAL work.
