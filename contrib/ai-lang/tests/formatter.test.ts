import * as fs from "fs";
import * as path from "path";
import { formatAI, isFormatted } from "../src/formatter";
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

function expectEqual(actual: string, expected: string, what: string) {
    if (actual !== expected) {
        throw new Error(
            `${what}:\n--- expected ---\n${expected}\n--- actual ---\n${actual}`
        );
    }
}

const projectRoot = path.join(__dirname, "..", "..");
const examplesDir = path.join(projectRoot, "examples");

function readExample(name: string): string {
    return fs.readFileSync(path.join(examplesDir, name), "utf-8");
}

check("hello.ai is already formatted", () => {
    const src = readExample("hello.ai");
    expectEqual(formatAI(src, "hello.ai"), src, "hello.ai");
});

check("greeting.ai is already formatted", () => {
    const src = readExample("greeting.ai");
    expectEqual(formatAI(src, "greeting.ai"), src, "greeting.ai");
});

check("error_demo.ai is already formatted (comments preserved)", () => {
    const src = readExample("error_demo.ai");
    expectEqual(formatAI(src, "error_demo.ai"), src, "error_demo.ai");
});

check("loops.ai is already formatted", () => {
    const src = readExample("loops.ai");
    expectEqual(formatAI(src, "loops.ai"), src, "loops.ai");
});

check("calc example files are already formatted", () => {
    for (const name of ["calc_main.ai", "calc_math.ai"]) {
        const src = readExample(name);
        expectEqual(formatAI(src, name), src, name);
    }
});

check("for/in loop formats canonically", () => {
    const input = `fn f(xs:List<Int>)->Int{var t:Int=0;for(x in xs){t=t+x;}return t;}`;
    const expected = [
        "fn f(xs: List<Int>) -> Int {",
        "    var t: Int = 0;",
        "    for (x in xs) {",
        "        t = t + x;",
        "    }",
        "    return t;",
        "}",
        "",
    ].join("\n");
    expectEqual(formatAI(input), expected, "for loop");
});

check("squashed program expands to canonical form", () => {
    const input = `fn f(x: Int) -> Int { if (x == 1) { return x; } else { return 1; } }`;
    const expected = [
        "fn f(x: Int) -> Int {",
        "    if (x == 1) {",
        "        return x;",
        "    } else {",
        "        return 1;",
        "    }",
        "}",
        "",
    ].join("\n");
    expectEqual(formatAI(input), expected, "squashed program");
});

check("spacing is normalized", () => {
    const input = [
        "fn g() -> Int {",
        "let x:Int=1+2;",
        "return x;",
        "}",
        "",
    ].join("\n");
    const expected = [
        "fn g() -> Int {",
        "    let x: Int = 1 + 2;",
        "    return x;",
        "}",
        "",
    ].join("\n");
    expectEqual(formatAI(input), expected, "spacing");
});

check("blank lines collapse to one", () => {
    const input = [
        "fn a() -> Int {",
        "    return 1;",
        "}",
        "",
        "",
        "",
        "fn b() -> Int {",
        "    return 2;",
        "}",
        "",
    ].join("\n");
    const expected = [
        "fn a() -> Int {",
        "    return 1;",
        "}",
        "",
        "fn b() -> Int {",
        "    return 2;",
        "}",
        "",
    ].join("\n");
    expectEqual(formatAI(input), expected, "blank lines");
});

check("braces inside strings do not change indent", () => {
    const input = [
        "fn h() -> String {",
        '    let s: String = "}{";',
        "    return s;",
        "}",
        "",
    ].join("\n");
    expectEqual(formatAI(input), input, "string braces");
});

check("comments are preserved", () => {
    const input = [
        "// header",
        "fn c() -> Int {",
        "    return 1; // one",
        "}",
        "",
    ].join("\n");
    expectEqual(formatAI(input), input, "comments");
});

check("comment-like text inside strings is not a comment", () => {
    const input = [
        "fn u() -> String {",
        '    let s: String = "http://x";',
        "    return s;",
        "}",
        "",
    ].join("\n");
    expectEqual(formatAI(input), input, "url string");
});

check("multi-line call keeps its shape", () => {
    const input = [
        "fn g() -> Int {",
        "    let r: Int = foo(",
        "        1",
        "    );",
        "    return r;",
        "}",
        "",
    ].join("\n");
    expectEqual(formatAI(input), input, "multi-line call");
});

check("struct fields each on their own line", () => {
    const input = [
        "struct P {",
        "    x: Int,",
        "    y: Int,",
        "}",
        "",
    ].join("\n");
    expectEqual(formatAI(input), input, "struct fields");
});

check("format is idempotent", () => {
    const messy = `fn m(a:Int,b:Int)->Int{let x:Int=a+b;if(x==0){return 0;}return x;}`;
    const once = formatAI(messy);
    expectEqual(formatAI(once), once, "idempotency");
});

check("unterminated string throws", () => {
    try {
        formatAI('fn b() -> String {\n    let s: String = "abc;\n    return s;\n}\n');
    } catch (e) {
        if (e instanceof AIError) return;
        throw new Error(`expected AIError, got ${String(e)}`);
    }
    throw new Error("expected AIError, but nothing was thrown");
});

check("isFormatted agrees with formatAI", () => {
    const src = readExample("hello.ai");
    if (!isFormatted(src, "hello.ai")) throw new Error("hello.ai should be formatted");
    if (isFormatted("fn x() -> Int { return 1; }")) throw new Error("squashed code should not be formatted");
});

check("empty input formats to a single newline", () => {
    expectEqual(formatAI(""), "\n", "empty input");
});

check("units.ai is already formatted", () => {
    const src = readExample("units.ai");
    expectEqual(formatAI(src, "units.ai"), src, "units.ai");
});

check("dimension annotations keep canonical spacing and are idempotent", () => {
    const messy = "fn f(a:Float[ m / s ^ 2 ],b: Int[kg*m^-1]) -> Float[1/s] {\n  return 1.0/a;\n}\n";
    const want = "fn f(a: Float[m/s^2], b: Int[kg*m^-1]) -> Float[1/s] {\n    return 1.0 / a;\n}\n";
    const once = formatAI(messy, "dim.ai");
    expectEqual(once, want, "dimension formatting");
    expectEqual(formatAI(once, "dim.ai"), once, "idempotence");
});

console.log(`\n${passed} passed, ${failed} failed`);
if (failed > 0) process.exit(1);
