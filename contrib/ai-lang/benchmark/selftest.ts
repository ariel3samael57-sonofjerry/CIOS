import * as fs from "fs";
import * as path from "path";
import { TASKS } from "./tasks";
import { cannedProvider } from "./provider";
import { runBenchmark, formatMarkdown, TaskResult } from "./harness";

/**
 * Harness self-test with a deterministic canned "model". Verifies the full
 * pipeline — generation, ai compilation via aic, TS strict compilation,
 * hidden-test execution, structured-error repair feedback, and reporting —
 * without needing an API key.
 *
 * Scripted behavior:
 *  - majority:      ai and ts both pass first-shot.
 *  - collatz_steps:  ai attempt 1 uses && (compile error AI0013), attempt 2
 *                    is correct → verifies the repair loop.
 *  - power:          ts attempt 1 has a type error, attempt 2 is correct.
 *  - multiply:       ai never produces a correct solution within budget →
 *                    verifies graceful failure recording.
 */
const CANNED: Record<string, string[]> = {
    "majority:ai": [
        `fn solve(a: Bool, b: Bool, c: Bool) -> Bool {
    if (a and b) { return true; }
    if (a and c) { return true; }
    if (b and c) { return true; }
    return false;
}`,
    ],
    "majority:ts": [
        `export function solve(a: boolean, b: boolean, c: boolean): boolean {
    return (a && b) || (a && c) || (b && c);
}`,
    ],
    "collatz_steps:ai": [
        // attempt 1: forbidden symbolic operator — must fail with AI0013
        `fn solve(n: Int) -> Int {
    var steps: Int = 0;
    while (n != 1) {
        if (n && 0) { n = n / 2; } else { n = 3 * n + 1; }
        steps = steps + 1;
    }
    return steps;
}`,
        // attempt 2: correct — parity via subtraction (no % or < available in ai)
        `fn solve(n: Int) -> Int {
    var steps: Int = 0;
    var x: Int = n;
    while (x != 1) {
        var y: Int = x;
        while (y != 0 and y != 1) {
            y = y - 2;
        }
        if (y == 0) {
            x = x / 2;
        } else {
            x = 3 * x + 1;
        }
        steps = steps + 1;
    }
    return steps;
}`,
    ],
    "collatz_steps:ts": [
        `export function solve(n: number): number {
    let steps = 0;
    while (n !== 1) {
        n = n % 2 === 0 ? n / 2 : 3 * n + 1;
        steps++;
    }
    return steps;
}`,
    ],
    "power:ai": [
        `fn solve(n: Int) -> Int {
    var result: Int = 1;
    var i: Int = 0;
    while (i != n) {
        result = result * 2;
        i = i + 1;
    }
    return result;
}`,
    ],
    "power:ts": [
        // attempt 1: strict-mode type error
        `export function solve(n: number): number {
    let result: string = 1;
    for (let i = 0; i < n; i++) result = result * 2;
    return result;
}`,
        // attempt 2: correct
        `export function solve(n: number): number {
    let result = 1;
    for (let i = 0; i < n; i++) result *= 2;
    return result;
}`,
    ],
    "multiply:ai": [
        // never correct — behaviorally wrong on every attempt
        `fn solve(a: Int, b: Int) -> Int {
    return a + b;
}`,
        `fn solve(a: Int, b: Int) -> Int {
    return a + b;
}`,
        `fn solve(a: Int, b: Int) -> Int {
    return a + b;
}`,
    ],
};

function expect(cond: boolean, msg: string) {
    if (!cond) {
        console.error("SELFTEST FAILED: " + msg);
        process.exit(1);
    }
}

function byId(results: TaskResult[], taskId: string, lang: "ai" | "ts"): TaskResult {
    const r = results.find((x) => x.taskId === taskId && x.lang === lang);
    if (!r) throw new Error(`missing result for ${taskId}:${lang}`);
    return r;
}

async function main() {
    const tasks = TASKS.filter((t) =>
        ["majority", "collatz_steps", "power", "multiply"].includes(t.id)
    );
    const report = await runBenchmark(cannedProvider(CANNED), tasks, ["ai", "ts"], 3);

    // majority: both first-shot pass
    const majAi = byId(report.results, "majority", "ai");
    expect(majAi.passed && majAi.firstShotPassed && majAi.attempts.length === 1,
        "majority:ai should pass first-shot");
    const majTs = byId(report.results, "majority", "ts");
    expect(majTs.passed && majTs.firstShotPassed && majTs.attempts.length === 1,
        "majority:ts should pass first-shot");

    // collatz ai: compile error AI0013 on attempt 1, repaired on attempt 2
    const colAi = byId(report.results, "collatz_steps", "ai");
    expect(!colAi.firstShotCompiled, "collatz:ai attempt 1 should fail to compile");
    expect(colAi.attempts[0].compileError?.includes("AI0013") === true,
        "collatz:ai attempt 1 should be AI0013, got: " + colAi.attempts[0].compileError);
    expect(colAi.passed && colAi.attempts.length === 2,
        "collatz:ai should pass on attempt 2 via the repair loop");

    // collatz ts: first-shot pass
    const colTs = byId(report.results, "collatz_steps", "ts");
    expect(colTs.passed && colTs.firstShotPassed, "collatz:ts should pass first-shot");

    // power ts: type error on attempt 1, repaired on attempt 2
    const powTs = byId(report.results, "power", "ts");
    expect(!powTs.firstShotCompiled, "power:ts attempt 1 should fail strict compilation");
    expect(powTs.passed && powTs.attempts.length === 2,
        "power:ts should pass on attempt 2 via the repair loop");

    // multiply ai: budget exhausted, recorded as failure, harness survives
    const mulAi = byId(report.results, "multiply", "ai");
    expect(!mulAi.passed && mulAi.attempts.length === 3,
        "multiply:ai should exhaust the budget and be recorded as FAIL");
    expect(mulAi.attempts.every((a) => a.compiled && !a.passedAllTests),
        "multiply:ai attempts should compile but fail behaviorally");

    // summary sanity
    expect(report.summary.ai.tasks === 4 && report.summary.ts.tasks === 4, "summary task counts");
    expect(Math.abs(report.summary.ai.passRate - 0.75) < 1e-9,
        "ai pass rate should be 3/4, got " + report.summary.ai.passRate);
    expect(Math.abs(report.summary.ai.meanAttemptsToPass! - 4 / 3) < 1e-9,
        "ai mean attempts to pass should be (1+2+1)/3 = 4/3, got " + report.summary.ai.meanAttemptsToPass);
    // power:ai passes first shot (covered above); verify explicitly
    const powAi = byId(report.results, "power", "ai");
    expect(powAi.passed && powAi.firstShotPassed && powAi.attempts.length === 1,
        "power:ai should pass first-shot");

    fs.writeFileSync(path.join(process.cwd(), ".bench", "selftest-report.json"), JSON.stringify(report, null, 2));
    console.log(formatMarkdown(report));
    console.log("\nSELFTEST PASSED — harness pipeline verified end-to-end.");
}

main();
