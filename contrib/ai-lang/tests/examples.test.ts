import * as fs from "fs";
import * as path from "path";
import * as cp from "child_process";
import * as ts from "typescript";
import { Lexer } from "../src/lexer";
import { Parser } from "../src/parser";
import { Transpiler } from "../src/transpiler";
import { isFormatted } from "../src/formatter";
import { typeCheckGenerated } from "../src/index";

// Behavioural tests for the larger .ai examples: each one is transpiled,
// type-checked, run, and its output compared with the expected values.

let passed = 0;
let failed = 0;

function check(name: string, fn: () => void) {
    try {
        fn();
        console.log(`PASS ${name}`);
        passed++;
    } catch (e) {
        console.error(`FAIL ${name}: ${(e as Error).message}`);
        failed++;
    }
}

const projectRoot = path.join(__dirname, "..", "..");
const examplesDir = path.join(projectRoot, "examples");
const tmpDir = path.join(projectRoot, ".tmp-tests");
fs.mkdirSync(tmpDir, { recursive: true });
let counter = 0;

function build(src: string, name: string): string {
    const ast = new Parser(new Lexer(src, `${name}.ai`).tokenize(), `${name}.ai`).parseProgram();
    const out = new Transpiler(ast, `${name}.ai`).transpile();
    const tsPath = path.join(tmpDir, `ex-${name}-${counter++}.ts`);
    fs.writeFileSync(tsPath, out);
    return tsPath;
}

function run(tsPath: string): string[] {
    const compiled = ts.transpileModule(fs.readFileSync(tsPath, "utf-8"), {
        compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020 },
    });
    const jsPath = tsPath.replace(/\.ts$/, ".js");
    fs.writeFileSync(jsPath, compiled.outputText);
    const r = cp.spawnSync("node", [jsPath], { encoding: "utf-8", cwd: projectRoot });
    if (r.status !== 0) throw new Error(`exit ${r.status}: ${r.stderr}`);
    return (r.stdout ?? "").split("\n").filter((l) => l !== "");
}

const circuit = fs.readFileSync(path.join(examplesDir, "circuit_sim.ai"), "utf-8");

check("circuit_sim.ai is already formatted", () => {
    if (!isFormatted(circuit, "circuit_sim.ai")) throw new Error("run aic fmt on examples/circuit_sim.ai");
});

check("circuit_sim.ai type-checks and the 4-bit ripple adder matches integer addition", () => {
    const tsPath = build(circuit, "circuit");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
    const lines = run(tsPath);
    if (lines.join(",") !== "16,30,0") throw new Error("expected 16,30,0 got " + lines.join(","));
});

check("circuit_sim.ai test bench detects a broken circuit (carry-out dropped)", () => {
    const broken = circuit.replace("out = out + 16;", "out = out + 0;");
    if (broken === circuit) throw new Error("mutation did not apply");
    const lines = run(build(broken, "circuit-broken"));
    // The carry-out is wrong exactly when x + y >= 16: 120 of the 256 pairs.
    if (lines[2] !== "120") throw new Error("expected 120 mismatches, got " + lines[2]);
});

const timing = fs.readFileSync(path.join(examplesDir, "circuit_timing.ai"), "utf-8");

check("circuit_timing.ai is already formatted", () => {
    if (!isFormatted(timing, "circuit_timing.ai")) throw new Error("run aic fmt on examples/circuit_timing.ai");
});

check("circuit_timing.ai matches the hand-computed critical paths of a ripple-carry adder", () => {
    const tsPath = build(timing, "timing");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
    // xor = 5 ps, and = or = 2 ps. Carry into bit n arrives at 4n + 5, a sum
    // at 4n + 6: 1 bit 10, 4 bits 22, 8 bits 38; slack(8, 100) = 62; and the
    // widest adder in a 100 ps period is 23 bits (4 * 23 + 6 = 98).
    const lines = run(tsPath);
    if (lines.join(",") !== "10,22,38,62,23") throw new Error("expected 10,22,38,62,23 got " + lines.join(","));
});

check("circuit_timing.ai responds to gate delays (a faster xor shortens the path)", () => {
    const faster = timing.replace(
        "return gate_delay_not() + gate_delay_and() + gate_delay_or();",
        "return gate_delay_and();",
    );
    if (faster === timing) throw new Error("mutation did not apply");
    const lines = run(build(faster, "timing-fast"));
    if (Number(lines[0]) >= 10) throw new Error("expected a shorter 1-bit path than 10, got " + lines[0]);
});

console.log(`\n${passed} passed, ${failed} failed`);
if (failed > 0) process.exit(1);
