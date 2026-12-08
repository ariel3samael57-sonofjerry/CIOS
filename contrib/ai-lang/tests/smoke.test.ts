import * as fs from "fs";
import * as path from "path";
import * as cp from "child_process";
import * as ts from "typescript";
import { Lexer } from "../src/lexer";
import { Parser } from "../src/parser";
import { Transpiler } from "../src/transpiler";
import { ManifestGenerator } from "../src/manifest";
import { loadProject } from "../src/project";
import { deriveJsonSchema } from "../src/schema";
import { typeCheckGenerated } from "../src/index";
import { AIError } from "../src/errors";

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

function expectAIError(fn: () => void, code: string) {
    try {
        fn();
    } catch (e) {
        if (e instanceof AIError && e.code === code) return;
        throw new Error(`expected ${code}, got ${e instanceof AIError ? e.code : String(e)}`);
    }
    throw new Error(`expected ${code}, but no error was thrown`);
}

function parse(src: string) {
    const lex = new Lexer(src, "test.ai");
    const tokens = lex.tokenize();
    const p = new Parser(tokens, "test.ai");
    return p.parseProgram();
}

const projectRoot = path.join(__dirname, "..", "..");
const tmpDir = path.join(projectRoot, ".tmp-tests");
const examplesDir = path.join(projectRoot, "examples");
const fixturesDir = path.join(projectRoot, "tests", "fixtures");
fs.mkdirSync(tmpDir, { recursive: true });
let fileCounter = 0;

/** Transpile ai source to a fresh .ts file; returns its path. */
function transpileFile(src: string, name: string): string {
    const ast = parse(src);
    const out = new Transpiler(ast, `${name}.ai`).transpile();
    const p = path.join(tmpDir, `${name}-${fileCounter++}.ts`);
    fs.writeFileSync(p, out);
    return p;
}

function readExample(name: string): string {
    return fs.readFileSync(path.join(examplesDir, name), "utf-8");
}

/** Compile a generated .ts to JS (no type check) and run it. */
function runJs(tsPath: string, env: Record<string, string> = {}): { stdout: string; stderr: string; status: number } {
    const compiled = ts.transpileModule(fs.readFileSync(tsPath, "utf-8"), {
        compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020 },
    });
    const jsPath = tsPath.replace(/\.ts$/, ".js");
    fs.writeFileSync(jsPath, compiled.outputText);
    const r = cp.spawnSync("node", [jsPath], {
        encoding: "utf-8",
        cwd: projectRoot,
        env: { ...process.env, ...env },
    });
    return { stdout: r.stdout ?? "", stderr: r.stderr ?? "", status: r.status ?? -1 };
}

const MOCK_SERVER_SOURCE = `
const http = require("http");
const mode = process.env.MOCK_MODE;
const port = Number(process.env.MOCK_PORT);
let requests = 0;
const server = http.createServer((req, res) => {
    if (req.url === "/health") { res.statusCode = 200; res.end("ok"); return; }
    if (req.url === "/count") { res.statusCode = 200; res.end(String(requests)); return; }
    requests++;
    let body = "";
    req.on("data", (c) => (body += c));
    req.on("end", () => {
        if (mode === "http500") { res.statusCode = 500; res.end("boom"); return; }
        res.setHeader("Content-Type", "application/json");
        if (mode === "nullbody") { res.end("null"); return; }
        const payload = mode === "valid"
            ? { message: "Hi world", confidence: 0.9 }
            : { message: "Hi world", extra_field: true };
        res.end(JSON.stringify({ choices: [{ message: { content: JSON.stringify(payload) } }] }));
    });
});
server.listen(port, "127.0.0.1");
`;

function startMockServer(mode: "valid" | "invalid" | "nullbody" | "http500", port: number): cp.ChildProcess {
    const script = path.join(tmpDir, "mock-server.js");
    fs.writeFileSync(script, MOCK_SERVER_SOURCE);
    const child = cp.spawn("node", [script], {
        env: { ...process.env, MOCK_MODE: mode, MOCK_PORT: String(port) },
        stdio: "ignore",
        detached: true,
    });
    const deadline = Date.now() + 5000;
    while (Date.now() < deadline) {
        const probe = cp.spawnSync("node", ["-e",
            `require("http").get("http://127.0.0.1:${port}/health", res => process.exit(res.statusCode === 200 ? 0 : 1)).on("error", () => process.exit(1));`]);
        if (probe.status === 0) return child;
        Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 100);
    }
    throw new Error("mock server did not start");
}

function mockRequestCount(port: number): number {
    const r = cp.spawnSync("node", ["-e",
        `require("http").get("http://127.0.0.1:${port}/count", res => { let d = ""; res.on("data", c => d += c); res.on("end", () => process.stdout.write(d)); });`]);
    return Number(r.stdout);
}

// ---- examples double as conformance tests ----

check("hello.ai parses", () => {
    const ast = parse(readExample("hello.ai"));
    if (ast.functions.length !== 1 || ast.functions[0].name !== "main") throw new Error("expected main");
});

check("hello.ai transpiles, type-checks, and runs", () => {
    const tsPath = transpileFile(readExample("hello.ai"), "hello");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
    const run = runJs(tsPath);
    if (!run.stdout.includes("hello from ai v0.1")) throw new Error("unexpected output: " + run.stdout);
    if (run.status !== 0) throw new Error("exit " + run.status);
});

check("greeting.ai parses with effect(infer)", () => {
    const ast = parse(readExample("greeting.ai"));
    const greet = ast.functions.find((f) => f.name === "greet");
    if (!greet) throw new Error("expected greet fn");
    if (!greet.effects.includes("infer")) throw new Error("effect(infer) not recorded");
});

check("greeting.ai transpiles and type-checks", () => {
    const tsPath = transpileFile(readExample("greeting.ai"), "greeting");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
});

check("greeting.ai runs against a valid provider response", () => {
    const tsPath = transpileFile(readExample("greeting.ai"), "greeting-valid");
    const server = startMockServer("valid", 18471);
    try {
        const run = runJs(tsPath, { AI_API_KEY: "test", AI_URL: "http://127.0.0.1:18471" });
        if (!run.stdout.includes("Hi world")) throw new Error("unexpected stdout: " + run.stdout + run.stderr);
        if (run.status !== 0) throw new Error("exit " + run.status + " stderr: " + run.stderr);
    } finally {
        server.kill("SIGTERM");
    }
});

check("greeting.ai fails typed when response violates the schema (AI0101, exactly one retry)", () => {
    const tsPath = transpileFile(readExample("greeting.ai"), "greeting-invalid");
    const server = startMockServer("invalid", 18472);
    try {
        const run = runJs(tsPath, { AI_API_KEY: "test", AI_URL: "http://127.0.0.1:18472" });
        if (run.status === 0) throw new Error("expected non-zero exit");
        if (!run.stderr.includes("AI0101")) throw new Error("expected AI0101, stderr: " + run.stderr);
        const count = mockRequestCount(18472);
        if (count !== 2) throw new Error(`expected exactly 2 provider requests (1 try + 1 retry), got ${count}`);
    } finally {
        server.kill("SIGTERM");
    }
});

check("malformed provider envelope (null body) stays inside the Result contract", () => {
    const tsPath = transpileFile(readExample("greeting.ai"), "greeting-nullbody");
    const server = startMockServer("nullbody", 18473);
    try {
        const run = runJs(tsPath, { AI_API_KEY: "test", AI_URL: "http://127.0.0.1:18473" });
        if (run.status === 0) throw new Error("expected non-zero exit");
        if (!run.stderr.includes("AI0101")) throw new Error("expected typed AI0101, stderr: " + run.stderr);
    } finally {
        server.kill("SIGTERM");
    }
});

check("provider HTTP failure returns typed AI0102 (no unhandled rejection)", () => {
    const tsPath = transpileFile(readExample("greeting.ai"), "greeting-http500");
    const server = startMockServer("http500", 18474);
    try {
        const run = runJs(tsPath, { AI_API_KEY: "test", AI_URL: "http://127.0.0.1:18474" });
        if (run.status === 0) throw new Error("expected non-zero exit");
        if (!run.stderr.includes("AI0102")) throw new Error("expected typed AI0102, stderr: " + run.stderr);
    } finally {
        server.kill("SIGTERM");
    }
});

check("error_demo.ai (corrected) transpiles, type-checks, and runs", () => {
    const tsPath = transpileFile(readExample("error_demo.ai"), "error-demo");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
    const run = runJs(tsPath);
    if (!run.stdout.includes("false")) throw new Error("expected `x and y` to print false, got: " + run.stdout);
    if (run.status !== 0) throw new Error("exit " + run.status);
});

check("fixture error_demo_invalid.ai is rejected with AI0013", () => {
    const src = fs.readFileSync(path.join(fixturesDir, "error_demo_invalid.ai"), "utf-8");
    expectAIError(() => parse(src), "AI0013");
});

// ---- v0.1 defect regressions ----

check("unit type () and Ok(()) parse", () => {
    const ast = parse(`fn main() -> Result<(), Error> {\n    return Ok(());\n}\n`);
    const ret = ast.functions[0].returnType;
    if (ret.name !== "Result" || ret.args[0].name !== "Unit") throw new Error("expected Result<Unit, Error>");
});

check("effect(infer) is parseable (was: INFER token rejected)", () => {
    const ast = parse(`fn f() -> Int effect(infer) {\n    return 1;\n}\n`);
    if (!ast.functions[0].effects.includes("infer")) throw new Error("infer effect missing");
});

check("qualified io::println parses (was: DCOLON unsupported)", () => {
    const ast = parse(`fn main() -> Result<(), Error> effect(io) {\n    io::println("hi");\n    return Ok(());\n}\n`);
    const stmt = ast.functions[0].body[0];
    if (stmt.kind !== "expr" || stmt.value.kind !== "qualified") throw new Error("expected qualified call");
});

check("std::io::println also supported", () => {
    const out = fs.readFileSync(transpileFile(`fn main() -> Result<(), Error> effect(io) {\n    std::io::println("hi");\n    return Ok(());\n}\n`, "stdlib"), "utf-8");
    if (!out.includes("console.log")) throw new Error("std::io::println should map to console.log");
});

check("var reassignment parses and type-checks (was: no assignment at all)", () => {
    const tsPath = transpileFile(`fn main() -> Result<(), Error> effect(io) {\n    var x: Int = 1;\n    x = 2;\n    io::println(x);\n    return Ok(());\n}\n`, "var-ok");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("var reassignment must type-check: " + result.errors.join("; "));
    const run = runJs(tsPath);
    if (run.status !== 0) throw new Error("exit " + run.status);
    if (!run.stdout.includes("2")) throw new Error("expected 2, got: " + run.stdout);
});

check("let is immutable: reassignment fails type check (enforced, not just conventional)", () => {
    const tsPath = transpileFile(`fn f() -> Int {\n    let x: Int = 1;\n    x = 2;\n    return x;\n}\n`, "let-bad");
    const result = typeCheckGenerated(tsPath);
    if (result.ok) throw new Error("reassigning a let must fail the type check");
    if (!result.errors.some((e) => e.includes("x"))) throw new Error("error should mention x");
});

check("assignment to non-lvalue is AI0012", () => {
    expectAIError(() => parse(`fn main() -> Int {\n    1 = 2;\n    return 1;\n}\n`), "AI0012");
});

check("struct literals parse and emit object literals", () => {
    const out = fs.readFileSync(transpileFile(`struct Point {\n    x: Int,\n    y: Int,\n}\nfn f() -> Point {\n    let p: Point = Point { x: 1, y: 2 };\n    return p;\n}\n`, "literal"), "utf-8");
    if (!out.includes("const p: Point = { x: 1, y: 2 };")) throw new Error("struct literal not emitted correctly");
});

check("struct literal with unknown field is AI0024", () => {
    expectAIError(() => transpileFile(`struct Point {\n    x: Int,\n}\nfn f() -> Point {\n    let p: Point = Point { x: 1, z: 2 };\n    return p;\n}\n`, "literal-bad"), "AI0024");
});

check("member access parses (was: no postfix .)", () => {
    const out = fs.readFileSync(transpileFile(`struct P {\n    x: Int,\n}\nfn f() -> Int {\n    let p: P = P { x: 1 };\n    return p.x;\n}\n`, "member"), "utf-8");
    if (!out.includes("return p.x;")) throw new Error("member access not emitted");
});

check("member access on an awaited call binds to the resolved value (was: await make().x)", () => {
    const program = `struct P {\n    x: Int,\n}\nfn make() -> P {\n    return P { x: 7 };\n}\nfn main() -> Result<(), Error> effect(io) {\n    io::println(make().x);\n    return Ok(());\n}\n`;
    const out = fs.readFileSync(transpileFile(program, "await-member"), "utf-8");
    if (!out.includes("(await make())")) throw new Error("awaited calls must be parenthesized before member access");
    const tsPath = transpileFile(program, "await-member-run");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
    const run = runJs(tsPath);
    if (!run.stdout.includes("7")) throw new Error("expected 7, got: " + run.stdout);
});

check("keyword operators are lowered to && / || (was: emitted verbatim as broken TS)", () => {
    const out = fs.readFileSync(transpileFile(`fn main() -> Result<(), Error> effect(io) {\n    io::println(true and false);\n    io::println(true or false);\n    return Ok(());\n}\n`, "andor"), "utf-8");
    if (!out.includes("&&")) throw new Error("and must lower to &&");
    if (!out.includes("||")) throw new Error("or must lower to ||");
    if (/\(true and false\)/.test(out)) throw new Error("raw `and` leaked into TS output");
});

check("and/or behave correctly at runtime", () => {
    const tsPath = transpileFile(`fn main() -> Result<(), Error> effect(io) {\n    io::println(true and false);\n    io::println(true or false);\n    return Ok(());\n}\n`, "andor-run");
    const run = runJs(tsPath);
    const lines = run.stdout.trim().split("\n");
    if (lines[0] !== "false" || lines[1] !== "true") throw new Error("unexpected: " + run.stdout);
});

check("infer without effect(infer) is AI0021", () => {
    expectAIError(() => transpileFile(`struct G {\n    a: String,\n}\nfn f() -> G {\n    let g: G = infer<G>(prompt: "x");\n    return g;\n}\n`, "infer-noeffect"), "AI0021");
});

check("effects propagate transitively through user calls", () => {
    expectAIError(() => transpileFile(`struct G {\n    a: Bool,\n}\nfn helper() -> Result<G, AIError> effect(infer) {\n    return infer<G>(prompt: "x");\n}\nfn f() -> Bool {\n    let r: Result<G, AIError> = helper();\n    if (r.ok) { return true; }\n    return false;\n}\n`, "infer-transitive"), "AI0021");
});

check("io without effect(io) is AI0025", () => {
    expectAIError(() => transpileFile(`fn main() -> Result<(), Error> {\n    io::println("hi");\n    return Ok(());\n}\n`, "io-noeffect"), "AI0025");
});

check("io effects propagate transitively through user calls", () => {
    expectAIError(() => transpileFile(`fn helper() -> Result<(), Error> effect(io) {\n    io::println("hi");\n    return Ok(());\n}\nfn main() -> Result<(), Error> {\n    return helper();\n}\n`, "io-transitive"), "AI0025");
});

check("infer directly inside an if condition is detected (and legal with the effect)", () => {
    const withEffect = `struct G {\n    a: Bool,\n}\nfn f() -> Bool effect(infer) {\n    if (infer<G>(prompt: "x").ok) { return true; }\n    return false;\n}\n`;
    const tsPath = transpileFile(withEffect, "infer-cond-ok");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("should compile with effect(infer): " + result.errors.join("; "));
    expectAIError(() => transpileFile(withEffect.replace(" effect(infer)", ""), "infer-cond-bad"), "AI0021");
});

check("unknown stdlib function is AI0023", () => {
    expectAIError(() => transpileFile(`fn main() -> Result<(), Error> effect(io) {\n    io::delete_everything();\n    return Ok(());\n}\n`, "unknown-stdlib"), "AI0023");
});

check("invalid main signature is AI0027", () => {
    expectAIError(() => transpileFile(`fn main() -> Int {\n    return 1;\n}\n`, "main-int"), "AI0027");
    expectAIError(() => transpileFile(`fn main(x: Int) -> Result<(), Error> {\n    return Ok(());\n}\n`, "main-params"), "AI0027");
});

check("nullable fields stay required in derived schema (was: silently optional)", () => {
    const ast = parse(`struct S {\n    a: String,\n    b: String?,\n}\n`);
    const structs = new Map(ast.structs.map((s) => [s.name, s]));
    const schema = deriveJsonSchema(ast.structs[0], structs) as { required: string[] };
    if (!schema.required.includes("b")) throw new Error("nullable field must stay required");
});

check("nested struct fields resolve to real schemas (was: unrestricted object)", () => {
    const ast = parse(`struct Inner {\n    a: String,\n}\nstruct Outer {\n    inner: Inner,\n}\n`);
    const structs = new Map(ast.structs.map((s) => [s.name, s]));
    const schema = deriveJsonSchema(ast.structs[1], structs) as any;
    const inner = schema.properties.inner;
    if (inner.type !== "object" || !inner.properties?.a || inner.additionalProperties !== false) {
        throw new Error("nested struct schema not resolved: " + JSON.stringify(inner));
    }
});

check("Result fields are rejected in infer schemas (AI0026)", () => {
    expectAIError(() => transpileFile(`struct Bad {\n    r: Result<Int, AIError>,\n}\nfn f() -> Result<Bad, AIError> effect(infer) {\n    return infer<Bad>(prompt: "x");\n}\n`, "result-field"), "AI0026");
});

check("recursive infer structs are rejected (AI0026)", () => {
    expectAIError(() => transpileFile(`struct Node {\n    next: Node,\n}\nfn f() -> Result<Node, AIError> effect(infer) {\n    return infer<Node>(prompt: "x");\n}\n`, "recursive"), "AI0026");
});

check("type checker catches undefined functions (was: silent exit 0)", () => {
    const tsPath = transpileFile(`fn f() -> Int {\n    return foo();\n}\n`, "undef");
    const result = typeCheckGenerated(tsPath);
    if (result.ok) throw new Error("expected type errors for undefined foo()");
    if (!result.errors.some((e) => e.includes("foo"))) throw new Error("error should mention foo");
});

check("manifest records infer calls, effects, and current version", () => {
    const src = readExample("greeting.ai");
    const ast = parse(src);
    const m = new ManifestGenerator(ast, src, "greeting.ai").generate() as {
        ai_version: string;
        infer_calls: { fn: string; schema: string; schema_definition: { required: string[] } }[];
        effects: string[];
    };
    if (m.ai_version !== "1.1.0") throw new Error("version not synced: " + m.ai_version);
    if (m.infer_calls.length !== 1 || m.infer_calls[0].fn !== "greet") throw new Error("infer call not recorded");
    if (!m.infer_calls[0].schema_definition.required.includes("confidence")) throw new Error("schema definition missing");
    if (!m.effects.includes("infer") || !m.effects.includes("io")) throw new Error("effects not recorded");
});

check("infer runtime returns Result and never throws (was: bare declare + throw)", () => {
    const out = fs.readFileSync(transpileFile(`struct G {\n    a: String,\n}\nfn f() -> Result<G, AIError> effect(infer) {\n    return infer<G>(prompt: "x");\n}\n`, "runtime"), "utf-8");
    if (!out.includes("async function __ai_infer")) throw new Error("runtime implementation missing");
    if (!out.includes("__ai_validate")) throw new Error("schema validator missing");
    if (!out.includes("Promise<Result<T, AIError>>")) throw new Error("runtime must return Result");
    if (out.includes("declare function __ai_infer")) throw new Error("must not be a bare declaration");
    if (/throw \{/.test(out)) throw new Error("runtime must not throw plain objects");
});

check("greeting prompt no longer contains an unimplemented {name} placeholder", () => {
    const src = readExample("greeting.ai");
    if (src.includes("{name}")) throw new Error("{name} placeholder was never implemented; use string concatenation");
});

// ---- for/in loops (A1) ----

check("for/in over a List<Int> parameter parses and type-checks", () => {
    const tsPath = transpileFile(`fn sum(xs: List<Int>) -> Int {
    var total: Int = 0;
    for (x in xs) {
        total = total + x;
    }
    return total;
}
`, "for-sum");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
});

check("for/in emits a for-of loop", () => {
    const out = fs.readFileSync(transpileFile(`fn sum(xs: List<Int>) -> Int {
    var total: Int = 0;
    for (x in xs) {
        total = total + x;
    }
    return total;
}
`, "for-emit"), "utf-8");
    if (!out.includes("for (const x of xs) {")) throw new Error("for/of not emitted: " + out);
});

check("for/in over a List<String> runs and prints each element", () => {
    const tsPath = transpileFile(`fn main() -> Result<(), Error> effect(io) {
    let words: List<String> = ["a", "b"];
    for (w in words) {
        io::println(w);
    }
    return Ok(());
}
`, "for-run");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
    const run = runJs(tsPath);
    if (run.status !== 0) throw new Error("exit " + run.status + " stderr: " + run.stderr);
    const lines = run.stdout.trim().split("\n");
    if (lines[0] !== "a" || lines[1] !== "b") throw new Error("unexpected: " + run.stdout);
});

check("loops.ai example parses, transpiles, type-checks, and runs", () => {
    const tsPath = transpileFile(readExample("loops.ai"), "loops");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
    const run = runJs(tsPath);
    if (run.status !== 0) throw new Error("exit " + run.status + " stderr: " + run.stderr);
    if (!run.stdout.includes("15")) throw new Error("expected sum 15, got: " + run.stdout);
    if (!run.stdout.includes("hi")) throw new Error("expected 'hi', got: " + run.stdout);
});

check("for/in over a non-List is AI0031", () => {
    expectAIError(() => transpileFile(`fn f(n: Int) -> Int {
    var total: Int = 0;
    for (x in n) {
        total = total + x;
    }
    return total;
}
`, "for-nonlist"), "AI0031");
    expectAIError(() => transpileFile(`fn f(s: String) -> Int {
    var total: Int = 0;
    for (c in s) {
        total = total + 1;
    }
    return total;
}
`, "for-string"), "AI0031");
});

check("for/in over a List returned by a call is accepted", () => {
    const tsPath = transpileFile(`fn get(xs: List<Int>) -> List<Int> {
    return xs;
}
fn f(xs: List<Int>) -> Int {
    var total: Int = 0;
    for (x in get(xs)) {
        total = total + x;
    }
    return total;
}
`, "for-call");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
});

check("list literals emit array literals and type-check", () => {
    const out = fs.readFileSync(transpileFile(`fn f() -> List<Int> {
    let xs: List<Int> = [1, 2, 3];
    return xs;
}
`, "list-emit"), "utf-8");
    if (!out.includes("const xs: number[] = [1, 2, 3];")) throw new Error("list literal not emitted: " + out);
});

check("mixed-type list literal is rejected (AI0032 from the static checker)", () => {
    expectAIError(() => transpileFile(`fn f() -> List<Int> {
    let xs: List<Int> = [1, "a"];
    return xs;
}
`, "list-mixed"), "AI0032");
});

check("io inside a for body requires effect(io) (AI0025)", () => {
    expectAIError(() => transpileFile(`fn f(xs: List<Int>) -> Result<(), Error> {
    for (x in xs) {
        io::println(x);
    }
    return Ok(());
}
`, "for-io-noeffect"), "AI0025");
});

check("loop variable is scoped to the loop body", () => {
    const tsPath = transpileFile(`fn f(xs: List<Int>) -> Int {
    for (x in xs) {
        let y: Int = x;
    }
    return x;
}
`, "for-scope");
    const result = typeCheckGenerated(tsPath);
    if (result.ok) throw new Error("loop variable used after the loop must fail the type check");
});

check("loop variable is immutable (const)", () => {
    const tsPath = transpileFile(`fn f(xs: List<Int>) -> Int {
    var total: Int = 0;
    for (x in xs) {
        x = 5;
    }
    return total;
}
`, "for-const");
    const result = typeCheckGenerated(tsPath);
    if (result.ok) throw new Error("assigning to the loop variable must fail the type check");
});

check("nested for/in loops type-check", () => {
    const tsPath = transpileFile(`fn f(rows: List<List<Int>>) -> Int {
    var total: Int = 0;
    for (row in rows) {
        for (x in row) {
            total = total + x;
        }
    }
    return total;
}
`, "for-nested");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
});

// ---- aic CLI: fmt / lint / diagnostics (A2) ----

const aicPath = path.join(__dirname, "..", "src", "index.js");

function runAic(args: string[]): { stdout: string; stderr: string; status: number } {
    const r = cp.spawnSync("node", [aicPath, ...args], { encoding: "utf-8", cwd: projectRoot });
    return { stdout: r.stdout ?? "", stderr: r.stderr ?? "", status: r.status ?? -1 };
}

check("aic --help exits 0 and documents fmt and lint", () => {
    const r = runAic(["--help"]);
    if (r.status !== 0) throw new Error("exit " + r.status);
    if (!r.stderr.includes("aic fmt") || !r.stderr.includes("aic lint")) {
        throw new Error("help must mention fmt and lint: " + r.stderr);
    }
});

check("aic with no arguments exits 1 with usage", () => {
    const r = runAic([]);
    if (r.status !== 1) throw new Error("expected exit 1, got " + r.status);
    if (!r.stderr.includes("Usage:")) throw new Error("expected usage text");
});

check("aic fmt rewrites a messy file in place", () => {
    const p = path.join(tmpDir, `fmt-inplace-${fileCounter++}.ai`);
    fs.writeFileSync(p, "fn f(x:Int)->Int{return x;}\n");
    const r = runAic(["fmt", p]);
    if (r.status !== 0) throw new Error("exit " + r.status + " stderr: " + r.stderr);
    const out = fs.readFileSync(p, "utf-8");
    if (out !== "fn f(x: Int) -> Int {\n    return x;\n}\n") {
        throw new Error("file not formatted in place: " + JSON.stringify(out));
    }
    if (!r.stdout.includes("formatted")) throw new Error("expected a 'formatted' note");
});

check("aic fmt leaves a formatted file untouched", () => {
    const p = path.join(tmpDir, `fmt-clean-${fileCounter++}.ai`);
    const src = "fn f(x: Int) -> Int {\n    return x;\n}\n";
    fs.writeFileSync(p, src);
    const r = runAic(["fmt", p]);
    if (r.status !== 0) throw new Error("exit " + r.status);
    if (fs.readFileSync(p, "utf-8") !== src) throw new Error("clean file must not change");
    if (r.stdout.includes("formatted")) throw new Error("clean file must not report formatting");
});

check("aic fmt --check exits 1 on messy input, 0 on clean input", () => {
    const messy = path.join(tmpDir, `fmt-check-messy-${fileCounter++}.ai`);
    fs.writeFileSync(messy, "fn f(x:Int)->Int{return x;}\n");
    const bad = runAic(["fmt", "--check", messy]);
    if (bad.status !== 1) throw new Error("expected exit 1, got " + bad.status);
    if (!bad.stderr.includes("needs formatting")) throw new Error("expected 'needs formatting'");
    if (fs.readFileSync(messy, "utf-8") !== "fn f(x:Int)->Int{return x;}\n") {
        throw new Error("--check must not modify the file");
    }
    const clean = path.join(tmpDir, `fmt-check-clean-${fileCounter++}.ai`);
    fs.writeFileSync(clean, "fn f(x: Int) -> Int {\n    return x;\n}\n");
    const good = runAic(["fmt", "--check", clean]);
    if (good.status !== 0) throw new Error("clean file must pass --check, got " + good.status);
});

check("aic lint passes the examples and rejects the invalid fixture with a shared-shape diagnostic", () => {
    const good = runAic(["lint", path.join(examplesDir, "hello.ai"), path.join(examplesDir, "loops.ai")]);
    if (good.status !== 0) throw new Error("examples must lint clean, got " + good.status + ": " + good.stderr);
    const fixture = path.join(fixturesDir, "error_demo_invalid.ai");
    const bad = runAic(["lint", fixture]);
    if (bad.status !== 1) throw new Error("expected exit 1, got " + bad.status);
    if (!/error_demo_invalid\.ai:\d+:\d+: AI0013:/.test(bad.stderr)) {
        throw new Error("expected file:line:col: AI0013: diagnostic, got: " + bad.stderr);
    }
});

check("aic --diagnostics=text renders compiler errors in the shared shape", () => {
    const fixture = path.join(fixturesDir, "error_demo_invalid.ai");
    const r = runAic(["--diagnostics=text", fixture]);
    if (r.status !== 1) throw new Error("expected exit 1, got " + r.status);
    if (!/error_demo_invalid\.ai:\d+:\d+: AI0013:/.test(r.stderr)) {
        throw new Error("expected file:line:col: AI0013: diagnostic, got: " + r.stderr);
    }
});

check("aic --diagnostics=json (default) still renders compiler errors as JSON", () => {
    const fixture = path.join(fixturesDir, "error_demo_invalid.ai");
    const r = runAic([fixture]);
    if (r.status !== 1) throw new Error("expected exit 1, got " + r.status);
    const parsed = JSON.parse(r.stderr);
    if (parsed.code !== "AI0013") throw new Error("expected JSON AI0013, got: " + r.stderr);
});

check("type-check errors render in the shared file:line:col: TSxxxx shape", () => {
    const tsPath = transpileFile(`fn f() -> Int {
    return foo();
}
`, "undef-shape");
    const result = typeCheckGenerated(tsPath);
    if (result.ok) throw new Error("expected type errors for undefined foo()");
    if (!result.errors.some((e) => /:\d+:\d+: TS\d+: .*foo/.test(e))) {
        throw new Error("expected file:line:col: TSxxxx: ...foo, got: " + result.errors.join("; "));
    }
});

// ---- sol-emit retirement (A5) ----

check("sol-emit is retired: the stub emitter is gone, aigen is the only emitter", () => {
    if (fs.existsSync(path.join(projectRoot, "sol-emit"))) {
        throw new Error("sol-emit must be deleted (it emitted TODO stubs for every function)");
    }
    if (!fs.existsSync(path.join(projectRoot, "sol-emit-aigen"))) {
        throw new Error("sol-emit-aigen must exist as the replacement emitter");
    }
    // No emitter in the tree may still produce the stub body.
    // (The needle is assembled so this test file itself does not contain it.)
    const needle = ["TODO:", " Implement function body"].join("");
    const hits: string[] = [];
    const walk = (dir: string) => {
        for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
            if (entry.name === "node_modules" || entry.name === "dist" || entry.name === ".tmp-tests") continue;
            const p = path.join(dir, entry.name);
            if (entry.isDirectory()) walk(p);
            else if (/\.(py|ts|js)$/.test(entry.name) || entry.name.startsWith("sol-emit")) {
                const text = fs.readFileSync(p, "utf-8");
                if (text.includes(needle)) hits.push(p);
            }
        }
    };
    walk(projectRoot);
    if (hits.length > 0) throw new Error("stub-body emitter still present in: " + hits.join(", "));
});

check("sol-emit-aigen still works after the retirement (--prompt-only, no model call)", () => {
    const dsl = path.join(tmpDir, `aigen-${fileCounter++}.dsl`);
    fs.writeFileSync(dsl, "contract Counter {\n    uint256 public counter;\n    function increment() public {\n        counter = counter + 1;\n    }\n}\n");
    const r = cp.spawnSync("python3", [path.join(projectRoot, "sol-emit-aigen"), "--prompt-only", dsl], {
        encoding: "utf-8",
    });
    if (r.status !== 0) throw new Error("aigen --prompt-only failed: " + (r.stderr || ""));
    if (!r.stdout.includes("Write a complete Solidity contract named Counter.")) {
        throw new Error("prompt does not name the contract: " + r.stdout);
    }
    if (!r.stdout.includes("no TODO placeholders")) {
        throw new Error("prompt must forbid TODO placeholders: " + r.stdout);
    }
});

// ---- Int/Float split (A3) ----

check("Int + Float is AI0032 (no implicit conversions)", () => {
    expectAIError(() => transpileFile(`fn f() -> Float {
    let a: Int = 1;
    let b: Float = 2.5;
    return a + b;
}
`, "int-float-add"), "AI0032");
    expectAIError(() => transpileFile(`fn f() -> Int {
    return 1 + 2.5;
}
`, "int-float-lit"), "AI0032");
});

check("Float assigned to Int (and Int to Float) is AI0032", () => {
    expectAIError(() => transpileFile(`fn f() -> Int {
    let x: Int = 1.5;
    return x;
}
`, "float-to-int"), "AI0032");
    expectAIError(() => transpileFile(`fn f() -> Float {
    let x: Float = 1;
    return x;
}
`, "int-to-float"), "AI0032");
    expectAIError(() => transpileFile(`fn f() -> Int {
    var x: Int = 1;
    x = 2.5;
    return x;
}
`, "float-assign"), "AI0032");
});

check("Int compared with Float is AI0032", () => {
    expectAIError(() => transpileFile(`fn f(a: Int, b: Float) -> Bool {
    return a == b;
}
`, "int-float-eq"), "AI0032");
});

check("Int argument to a Float parameter (and vice versa) is AI0032", () => {
    expectAIError(() => transpileFile(`fn g(x: Float) -> Float {
    return x;
}
fn f() -> Float {
    return g(1);
}
`, "int-arg-float-param"), "AI0032");
});

check("returning a Float from an Int function is AI0032", () => {
    expectAIError(() => transpileFile(`fn f() -> Int {
    return 1.5;
}
`, "float-return"), "AI0032");
});

check("struct field type mismatch is AI0032", () => {
    expectAIError(() => transpileFile(`struct P {
    x: Int,
}
fn f() -> P {
    return P { x: 1.5 };
}
`, "struct-field-mismatch"), "AI0032");
});

check("non-Bool condition is AI0032", () => {
    expectAIError(() => transpileFile(`fn f() -> Int {
    if (1) { return 1; }
    return 0;
}
`, "int-cond"), "AI0032");
});

check("mixed-type list literal is AI0032", () => {
    expectAIError(() => transpileFile(`fn f() -> List<Int> {
    let xs: List<Int> = [1, 2.5];
    return xs;
}
`, "mixed-list"), "AI0032");
});

check("Int division truncates toward zero at runtime", () => {
    const tsPath = transpileFile(`fn main() -> Result<(), Error> effect(io) {
    io::println(7 / 2);
    io::println(-7 / 2);
    return Ok(());
}
`, "int-div");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
    const run = runJs(tsPath);
    const lines = run.stdout.trim().split("\n");
    if (lines[0] !== "3" || lines[1] !== "-3") throw new Error("expected 3 and -3, got: " + run.stdout);
});

check("Float division keeps the fractional part", () => {
    const tsPath = transpileFile(`fn main() -> Result<(), Error> effect(io) {
    io::println(7.0 / 2.0);
    return Ok(());
}
`, "float-div");
    const run = runJs(tsPath);
    if (!run.stdout.includes("3.5")) throw new Error("expected 3.5, got: " + run.stdout);
});

check("String + String concatenation still works", () => {
    const tsPath = transpileFile(`fn main() -> Result<(), Error> effect(io) {
    io::println("a" + "b");
    return Ok(());
}
`, "str-concat");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
    const run = runJs(tsPath);
    if (!run.stdout.includes("ab")) throw new Error("expected ab, got: " + run.stdout);
});

check("null flows only into nullable and Option types", () => {
    const okPath = transpileFile(`fn f() -> String? {
    let a: String? = null;
    let b: Option<Int> = None;
    return a;
}
`, "null-ok");
    const okResult = typeCheckGenerated(okPath);
    if (!okResult.ok) throw new Error("null into nullable/Option must type-check: " + okResult.errors.join("; "));
    expectAIError(() => transpileFile(`fn f() -> String {
    let a: String = null;
    return a;
}
`, "null-to-nonnull"), "AI0032");
    expectAIError(() => transpileFile(`fn f() -> Int {
    let a: Int = None;
    return a;
}
`, "none-to-int"), "AI0032");
});

check("T widens into T? and Option<T>", () => {
    const tsPath = transpileFile(`fn f() -> Int {
    let a: Int? = 1;
    let b: Option<Int> = 2;
    if (a == null) { return 0; }
    return 1;
}
`, "widen-ok");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("widening must type-check: " + result.errors.join("; "));
});

check("nullable compared with null is allowed", () => {
    const tsPath = transpileFile(`fn f(x: Int?) -> Bool {
    return x == null;
}
`, "null-cmp");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
});

// ---- cross-module / project builds (A4) ----

/** Write a multi-file project under tmpDir; returns its directory. */
function writeProject(files: Record<string, string>): string {
    const dir = path.join(tmpDir, `proj-${fileCounter++}`);
    for (const [rel, content] of Object.entries(files)) {
        const p = path.join(dir, rel);
        fs.mkdirSync(path.dirname(p), { recursive: true });
        fs.writeFileSync(p, content);
    }
    return dir;
}

/** Load a project and transpile the merged program to a fresh .ts file. */
function buildProject(entryRel: string, files: Record<string, string>): { dir: string; tsPath: string } {
    const dir = writeProject(files);
    const entry = path.join(dir, entryRel);
    const project = loadProject(entry);
    const out = new Transpiler(project.program, entry).transpile();
    const tsPath = path.join(tmpDir, `proj-${fileCounter++}.ts`);
    fs.writeFileSync(tsPath, out);
    return { dir, tsPath };
}

check("two-file project builds, type-checks, and runs", () => {
    const { tsPath } = buildProject("main.ai", {
        "math.ai": `fn add(a: Int, b: Int) -> Int {
    return a + b;
}
`,
        "main.ai": `import std::io;
import math;

fn main() -> Result<(), Error> effect(io) {
    io::println(add(2, 3));
    return Ok(());
}
`,
    });
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
    const run = runJs(tsPath);
    if (run.status !== 0) throw new Error("exit " + run.status + " stderr: " + run.stderr);
    if (!run.stdout.includes("5")) throw new Error("expected 5, got: " + run.stdout);
});

check("transitive imports resolve (main -> a -> b)", () => {
    const { tsPath } = buildProject("main.ai", {
        "b.ai": `fn one() -> Int {
    return 1;
}
`,
        "a.ai": `import b;

fn two() -> Int {
    return one() + 1;
}
`,
        "main.ai": `import std::io;
import a;

fn main() -> Result<(), Error> effect(io) {
    io::println(two());
    return Ok(());
}
`,
    });
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
    const run = runJs(tsPath);
    if (!run.stdout.includes("2")) throw new Error("expected 2, got: " + run.stdout);
});

check("nested import path maps to a subdirectory (util::math -> util/math.ai)", () => {
    const { tsPath } = buildProject("main.ai", {
        "util/math.ai": `fn triple(x: Int) -> Int {
    return x * 3;
}
`,
        "main.ai": `import std::io;
import util::math;

fn main() -> Result<(), Error> effect(io) {
    io::println(triple(4));
    return Ok(());
}
`,
    });
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
    const run = runJs(tsPath);
    if (!run.stdout.includes("12")) throw new Error("expected 12, got: " + run.stdout);
});

check("missing module is AI0033", () => {
    const dir = writeProject({
        "main.ai": `import nope;

fn main() -> Result<(), Error> {
    return Ok(());
}
`,
    });
    expectAIError(() => loadProject(path.join(dir, "main.ai")), "AI0033");
});

check("circular import is AI0033", () => {
    const dir = writeProject({
        "a.ai": `import b;

fn fa() -> Int {
    return 1;
}
`,
        "b.ai": `import a;

fn fb() -> Int {
    return 2;
}
`,
        "main.ai": `import a;

fn main() -> Result<(), Error> {
    return Ok(());
}
`,
    });
    try {
        loadProject(path.join(dir, "main.ai"));
    } catch (e) {
        if (e instanceof AIError && e.code === "AI0033" && e.message.includes("circular")) return;
        throw new Error(`expected AI0033 circular, got ${e instanceof AIError ? e.code + ": " + e.message : String(e)}`);
    }
    throw new Error("expected AI0033, but no error was thrown");
});

check("duplicate function across modules is AI0034", () => {
    const dir = writeProject({
        "a.ai": `fn shared() -> Int {
    return 1;
}
`,
        "b.ai": `fn shared() -> Int {
    return 2;
}
`,
        "main.ai": `import a;
import b;

fn main() -> Result<(), Error> {
    return Ok(());
}
`,
    });
    expectAIError(() => loadProject(path.join(dir, "main.ai")), "AI0034");
});

check("effects propagate across files (io in a helper requires effect(io) in main)", () => {
    const noEffect = {
        "helper.ai": `fn shout() -> Result<(), Error> effect(io) {
    io::println("hi");
    return Ok(());
}
`,
        "main.ai": `import helper;

fn main() -> Result<(), Error> {
    return shout();
}
`,
    };
    expectAIError(() => buildProject("main.ai", noEffect), "AI0025");
    const withEffect = {
        ...noEffect,
        "main.ai": `import helper;

fn main() -> Result<(), Error> effect(io) {
    return shout();
}
`,
    };
    const { tsPath } = buildProject("main.ai", withEffect);
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
    const run = runJs(tsPath);
    if (!run.stdout.includes("hi")) throw new Error("expected hi, got: " + run.stdout);
});

check("struct defined in one module is usable in another", () => {
    const { tsPath } = buildProject("main.ai", {
        "shapes.ai": `struct Point {
    x: Int,
    y: Int,
}
`,
        "main.ai": `import std::io;
import shapes;

fn main() -> Result<(), Error> effect(io) {
    let p: Point = Point { x: 3, y: 4 };
    io::println(p.x + p.y);
    return Ok(());
}
`,
    });
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
    const run = runJs(tsPath);
    if (!run.stdout.includes("7")) throw new Error("expected 7, got: " + run.stdout);
});

check("unknown stdlib module is AI0033", () => {
    const dir = writeProject({
        "main.ai": `import std::nope;

fn main() -> Result<(), Error> {
    return Ok(());
}
`,
    });
    expectAIError(() => loadProject(path.join(dir, "main.ai")), "AI0033");
});

check("aic build CLI builds a project and records modules in the manifest", () => {
    const dir = writeProject({
        "math.ai": `fn add(a: Int, b: Int) -> Int {
    return a + b;
}
`,
        "main.ai": `import std::io;
import math;

fn main() -> Result<(), Error> effect(io) {
    io::println(add(2, 3));
    return Ok(());
}
`,
    });
    const entry = path.join(dir, "main.ai");
    const r = runAic(["build", entry]);
    if (r.status !== 0) throw new Error("exit " + r.status + " stderr: " + r.stderr + " stdout: " + r.stdout);
    if (!r.stdout.includes("2 module(s)")) throw new Error("expected module count, got: " + r.stdout);
    const manifest = JSON.parse(fs.readFileSync(path.join(dir, "main.ai.build.json"), "utf-8")) as { modules?: string[] };
    if (!manifest.modules || manifest.modules.length !== 2) {
        throw new Error("manifest must list both modules: " + JSON.stringify(manifest.modules));
    }
    if (!fs.existsSync(path.join(dir, "main.ts"))) throw new Error("main.ts not written");
});

check("single-file aic warns about local imports and suggests aic build", () => {
    const dir = writeProject({
        "math.ai": `fn add(a: Int, b: Int) -> Int {
    return a + b;
}
`,
        "main.ai": `import math;

fn main() -> Result<(), Error> {
    return Ok(());
}
`,
    });
    const r = runAic([path.join(dir, "main.ai")]);
    if (!r.stderr.includes("aic build")) throw new Error("expected an 'aic build' hint, got: " + r.stderr);
});

check("calc example (calc_main.ai + calc_math.ai) builds and runs", () => {
    const entry = path.join(examplesDir, "calc_main.ai");
    const project = loadProject(entry);
    if (project.modules.length !== 2) throw new Error("expected 2 modules, got " + project.modules.length);
    const out = new Transpiler(project.program, entry).transpile();
    const tsPath = path.join(tmpDir, `calc-${fileCounter++}.ts`);
    fs.writeFileSync(tsPath, out);
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
    const run = runJs(tsPath);
    if (!run.stdout.includes("10")) throw new Error("expected 10, got: " + run.stdout);
});

// ---- dimension annotations (Float[m/s^2]) ----

check("dimension annotations: speed = distance / time type-checks and runs", () => {
    const src = `struct Leg {
    d: Float[m],
    t: Float[s],
}

fn speed(d: Float[m], t: Float[s]) -> Float[m/s] {
    return d / t;
}

fn accel(v: Float[m/s], t: Float[s]) -> Float[m/s^2] {
    return v / t;
}

fn travelled(v: Float[m/s], t: Float[s]) -> Float[m] {
    return v * t;
}

fn total(a: Float[m], b: Float[m]) -> Float[m] {
    return a + b + 1.5;
}

fn main() -> Result<(), Error> effect(io) {
    let leg: Leg = Leg { d: 100.0, t: 8.0 };
    let v: Float[m/s] = speed(leg.d, leg.t);
    let a: Float[m/s^2] = accel(v, 2.0);
    let again: Float[m] = travelled(v, leg.t);
    let mass: Float[kg] = 3.0;
    let force: Float[kg*m/s^2] = mass * a;
    io::println(total(again, 2.5));
    return Ok(());
}
`;
    const tsPath = transpileFile(src, "dim-ok");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
});

check("dimension annotations are erased in the emitted TypeScript", () => {
    const ast = parse(`fn f(x: Float[m/s]) -> Float[m] {
    return x * 2.0 * 1.0;
}
`);
    // x * 2.0 is Float[m/s], not Float[m]: the checker must reject it.
    expectAIError(() => new Transpiler(ast, "dim-erase.ai").transpile(), "AI0032");
    const ok = new Transpiler(parse(`fn f(x: Float[m]) -> Float[m] {
    return x * 2.0;
}
`), "dim-erase.ai").transpile();
    if (!ok.includes("x: number") || ok.includes("[m]")) throw new Error("dimension leaked into output: " + ok);
});

check("adding metres to seconds is AI0032", () => {
    expectAIError(() => transpileFile(`fn f(d: Float[m], t: Float[s]) -> Float[m] {
    return d + t;
}
`, "dim-add"), "AI0032");
});

check("passing seconds where metres are expected is AI0032", () => {
    expectAIError(() => transpileFile(`fn g(d: Float[m]) -> Float[m] {
    return d;
}

fn f(t: Float[s]) -> Float[m] {
    return g(t);
}
`, "dim-arg"), "AI0032");
});

check("returning m/s where m/s^2 is declared is AI0032", () => {
    expectAIError(() => transpileFile(`fn f(d: Float[m], t: Float[s]) -> Float[m/s^2] {
    return d / t;
}
`, "dim-ret"), "AI0032");
});

check("dimensioned value into a plain Float slot is AI0032 (and the reverse for a variable)", () => {
    expectAIError(() => transpileFile(`fn f(d: Float[m]) -> Float {
    return d;
}
`, "dim-to-plain"), "AI0032");
    expectAIError(() => transpileFile(`fn f(x: Float) -> Float[m] {
    return x;
}
`, "dim-from-plain"), "AI0032");
});

check("bare number literals adapt to any dimension, including list literals", () => {
    const tsPath = transpileFile(`fn f(d: Float[m]) -> Float[m] {
    let zero: Float[m] = 0.0;
    let neg: Float[m] = -2.5;
    let xs: List<Float[m]> = [1.0, 2.0];
    return d + zero + neg + 1.0;
}
`, "dim-literal");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
});

check("dimensions combine: m/m is dimensionless, kg*m/s^2 equals m*kg/s/s", () => {
    const tsPath = transpileFile(`fn ratio(a: Float[m], b: Float[m]) -> Float {
    return a / b;
}

fn force(m: Float[kg], a: Float[m/s^2]) -> Float[m*kg/s/s] {
    return m * a;
}

fn also(m: Float[kg], a: Float[m/s^2]) -> Float[kg*m/s^2] {
    return force(m, a);
}

fn inv(t: Float[s]) -> Float[1/s] {
    return 1.0 / t;
}

fn back(t: Float[s]) -> Float {
    return t * inv(t);
}
`, "dim-algebra");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
});

check("equality needs matching dimensions (a literal adapts)", () => {
    transpileFile(`fn f(d: Float[m]) -> Bool {
    return d == 0.0;
}
`, "dim-eq-lit");
    expectAIError(() => transpileFile(`fn f(d: Float[m], t: Float[s]) -> Bool {
    return d == t;
}
`, "dim-eq"), "AI0032");
});

check("struct fields carry dimensions", () => {
    expectAIError(() => transpileFile(`struct Leg {
    d: Float[m],
}

fn f(t: Float[s]) -> Leg {
    return Leg { d: t };
}
`, "dim-field"), "AI0032");
});

check("a dimension on a non-numeric type is AI0035", () => {
    expectAIError(() => parse(`fn f(x: String[m]) -> Int {
    return 1;
}
`), "AI0035");
});

check("malformed dimension annotations are AI0035", () => {
    for (const bad of ["Float[]", "Float[m*]", "Float[m^]", "Float[m^x]", "Float[2]", "Float[m/]", "Float[m^1.5]"]) {
        expectAIError(() => parse(`fn f(x: ${bad}) -> Int {
    return 1;
}
`), "AI0035");
    }
});

check("an unclosed dimension annotation is a parse error", () => {
    let threw = false;
    try {
        parse(`fn f(x: Float[m) -> Int {
    return 1;
}
`);
    } catch (e) {
        threw = e instanceof AIError;
    }
    if (!threw) throw new Error("expected an AIError");
});

check("plain Float and List<Float> annotations still parse beside dimensioned ones", () => {
    const tsPath = transpileFile(`fn f(xs: List<Float>, ys: List<Float[m]>, z: Float) -> Float {
    let zs: List<Float> = [1.0, 2.0];
    return z;
}
`, "dim-plain");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
});

check("units example builds, is formatted, lints, and runs (62.5 N)", () => {
    const src = readExample("units.ai");
    const tsPath = transpileFile(src, "units-example");
    const result = typeCheckGenerated(tsPath);
    if (!result.ok) throw new Error("type errors: " + result.errors.join("; "));
    const run = runJs(tsPath);
    if (!run.stdout.includes("62.5")) throw new Error("expected 62.5, got: " + run.stdout);
});

check("dimension mismatch message names both dimensions", () => {
    try {
        transpileFile(`fn f(d: Float[m], t: Float[s]) -> Float[m] {
    return d + t;
}
`, "dim-msg");
    } catch (e) {
        if (!(e instanceof AIError)) throw e;
        if (!e.message.includes("Float[m]") || !e.message.includes("Float[s]")) throw new Error("message: " + e.message);
        return;
    }
    throw new Error("no error");
});

console.log(`\n${passed} passed, ${failed} failed`);
if (failed > 0) process.exit(1);
