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

console.log(`\n${passed} passed, ${failed} failed`);
if (failed > 0) process.exit(1);
