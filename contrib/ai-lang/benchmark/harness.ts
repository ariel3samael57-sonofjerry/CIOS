import * as fs from "fs";
import * as path from "path";
import * as cp from "child_process";
import * as ts from "typescript";
import { Task, TestCase } from "./tasks";
import { AI_SPEC_CARD } from "./spec-card";
import { LLMProvider } from "./provider";

export type Lang = "ai" | "ts";

export interface AttemptRecord {
    attempt: number;
    compiled: boolean;
    compileError?: string;
    passedAllTests: boolean;
    failingTests: { args: unknown[]; expected: unknown; actual: string; timeout?: boolean }[];
    tokens?: number;
    durationMs: number;
}

export interface TaskResult {
    taskId: string;
    lang: Lang;
    passed: boolean;
    firstShotCompiled: boolean;
    firstShotPassed: boolean;
    attempts: AttemptRecord[];
    totalTokens?: number;
}

export interface BenchmarkReport {
    provider: string;
    langs: Lang[];
    maxAttempts: number;
    timestamp: string;
    results: TaskResult[];
    summary: Record<Lang, {
        tasks: number;
        firstShotCompileRate: number;
        firstShotPassRate: number;
        passRate: number;
        meanAttemptsToPass: number | null;
        totalTokens?: number;
    }>;
}

const BENCH_DIR = path.join(process.cwd(), ".bench");

export async function runBenchmark(
    provider: LLMProvider,
    tasks: Task[],
    langs: Lang[],
    maxAttempts: number
): Promise<BenchmarkReport> {
    const results: TaskResult[] = [];
    for (const task of tasks) {
        for (const lang of langs) {
            results.push(await runTask(provider, task, lang, maxAttempts));
        }
    }
    return {
        provider: provider.name,
        langs,
        maxAttempts,
        timestamp: new Date().toISOString(),
        results,
        summary: summarize(results, langs),
    };
}

async function runTask(provider: LLMProvider, task: Task, lang: Lang, maxAttempts: number): Promise<TaskResult> {
    const attempts: AttemptRecord[] = [];
    let passed = false;
    let totalTokens = 0;
    let firstShotCompiled = false;
    let firstShotPassed = false;

    for (let attempt = 1; attempt <= maxAttempts && !passed; attempt++) {
        const user = attempt === 1 ? initialPrompt(task, lang) : repairPrompt(task, lang, attempts);
        const started = Date.now();
        let content = "";
        let tokens: number | undefined;
        try {
            const r = await provider.complete({ system: systemPrompt(lang), user, taskId: task.id, lang, attempt });
            content = r.content;
            tokens = r.totalTokens;
        } catch (e) {
            attempts.push({
                attempt,
                compiled: false,
                compileError: `provider failure: ${(e as Error).message}`,
                passedAllTests: false,
                failingTests: [],
                durationMs: Date.now() - started,
            });
            continue;
        }
        totalTokens += tokens ?? 0;

        const code = extractCode(content);
        const rec: AttemptRecord = {
            attempt,
            compiled: false,
            passedAllTests: false,
            failingTests: [],
            tokens,
            durationMs: Date.now() - started,
        };

        if (!code.trim()) {
            rec.compileError = "model returned no code";
            attempts.push(rec);
            continue;
        }

        const compile = compileCode(code, task.id, lang, attempt);
        rec.compiled = compile.ok;
        if (!compile.ok) {
            rec.compileError = compile.error;
            attempts.push(rec);
            continue;
        }
        if (attempt === 1) firstShotCompiled = true;

        const testOutcome = runHiddenTests(compile.jsPath!, task.tests);
        rec.passedAllTests = testOutcome.passed;
        rec.failingTests = testOutcome.failures;
        if (testOutcome.passed) {
            passed = true;
            if (attempt === 1) firstShotPassed = true;
        }
        attempts.push(rec);
    }

    return {
        taskId: task.id,
        lang,
        passed,
        firstShotCompiled,
        firstShotPassed,
        attempts,
        totalTokens: totalTokens || undefined,
    };
}

// ---- prompts ----

function systemPrompt(lang: Lang): string {
    if (lang === "ai") {
        return (
            "You are an expert programmer. You write correct code on the first try. " +
            "Respond with ONLY a single code block containing the complete file — no explanations."
        );
    }
    return (
        "You are an expert TypeScript programmer. You write correct, strict-mode-clean code on the first try. " +
        "Respond with ONLY a single code block containing the complete file — no explanations."
    );
}

function initialPrompt(task: Task, lang: Lang): string {
    if (lang === "ai") {
        return (
            `${AI_SPEC_CARD}\n\n# Task\n\n${task.description}\n\n` +
            `Your file must define exactly this function (helpers and structs are allowed, but no main):\n\n` +
            "```\n" + task.signature.ai + "\n```\n\n" +
            "Respond with the complete .ai file in one code block."
        );
    }
    return (
        `${task.description}\n\n` +
        `Your file must define exactly this function (helpers are allowed, no other side effects at module load):\n\n` +
        "```typescript\n" + task.signature.ts + "\n```\n\n" +
        "The file will be compiled with TypeScript in strict mode and the function will be called with hidden test inputs. " +
        "Respond with the complete .ts file in one code block."
    );
}

function repairPrompt(task: Task, lang: Lang, attempts: AttemptRecord[]): string {
    const last = attempts[attempts.length - 1];
    let feedback: string;
    if (!last.compiled) {
        feedback = `Your previous code FAILED TO COMPILE with this error:\n\n${last.compileError}`;
    } else {
        const failures = last.failingTests
            .map(
                (f) =>
                    `- solve(${f.args.map((a) => JSON.stringify(a)).join(", ")})` +
                    ` → expected ${JSON.stringify(f.expected)}, got ${f.actual}${f.timeout ? " (timed out)" : ""}`
            )
            .join("\n");
        feedback = `Your previous code compiled but FAILED these hidden tests:\n\n${failures}`;
    }
    if (lang === "ai") {
        return (
            `${AI_SPEC_CARD}\n\n# Task\n\n${task.description}\n\n` +
            `Your file must define exactly this function (helpers and structs are allowed, but no main):\n\n` +
            "```\n" + task.signature.ai + "\n```\n\n" +
            feedback +
            "\n\nFix the code. Respond with the complete corrected .ai file in one code block."
        );
    }
    return (
        `${task.description}\n\n` +
        `Your file must define exactly this function:\n\n` +
        "```typescript\n" + task.signature.ts + "\n```\n\n" +
        feedback +
        "\n\nFix the code. Respond with the complete corrected .ts file in one code block. " +
        "The file will be compiled with TypeScript in strict mode."
    );
}

// ---- code extraction ----

export function extractCode(content: string): string {
    const fence = content.match(/```[a-zA-Z]*\n([\s\S]*?)```/);
    if (fence) return fence[1].trim();
    return content.trim();
}

// ---- compilation ----

interface CompileOutcome {
    ok: boolean;
    error?: string;
    jsPath?: string;
}

function compileCode(code: string, taskId: string, lang: Lang, attempt: number): CompileOutcome {
    const dir = path.join(BENCH_DIR, lang, taskId);
    fs.mkdirSync(dir, { recursive: true });
    if (lang === "ai") {
        const aiPath = path.join(dir, `attempt${attempt}.ai`);
        fs.writeFileSync(aiPath, code);
        const r = cp.spawnSync("node", [path.join("dist", "src", "index.js"), aiPath], {
            encoding: "utf-8",
            cwd: process.cwd(),
            timeout: 30_000,
        });
        if (r.status !== 0) {
            return { ok: false, error: (r.stderr || r.stdout || "unknown compile error").trim() };
        }
        const tsPath = aiPath.replace(/\.ai$/, ".ts");
        return { ok: true, jsPath: transpileToJs(tsPath) };
    }
    const tsPath = path.join(dir, `attempt${attempt}.ts`);
    fs.writeFileSync(tsPath, code);
    const program = ts.createProgram([tsPath], {
        strict: true,
        noEmit: true,
        target: ts.ScriptTarget.ES2020,
        module: ts.ModuleKind.CommonJS,
        esModuleInterop: true,
        skipLibCheck: true,
    });
    const diags = ts
        .getPreEmitDiagnostics(program)
        .filter((d) => d.category === ts.DiagnosticCategory.Error);
    if (diags.length > 0) {
        const errors = diags
            .map((d) => {
                const loc =
                    d.file && d.start !== undefined
                        ? ` (${d.file.fileName}:${d.file.getLineAndCharacterOfPosition(d.start).line + 1})`
                        : "";
                return ts.flattenDiagnosticMessageText(d.messageText, " ") + loc;
            })
            .join("\n");
        return { ok: false, error: errors };
    }
    return { ok: true, jsPath: transpileToJs(tsPath) };
}

function transpileToJs(tsPath: string): string {
    const compiled = ts.transpileModule(fs.readFileSync(tsPath, "utf-8"), {
        compilerOptions: {
            module: ts.ModuleKind.CommonJS,
            target: ts.ScriptTarget.ES2020,
        },
    });
    const jsPath = tsPath.replace(/\.ts$/, ".js");
    fs.writeFileSync(jsPath, compiled.outputText);
    return jsPath;
}

// ---- hidden test execution (isolated child process per case) ----

interface TestOutcome {
    passed: boolean;
    failures: { args: unknown[]; expected: unknown; actual: string; timeout?: boolean }[];
}

function runHiddenTests(jsPath: string, tests: TestCase[]): TestOutcome {
    const failures: TestOutcome["failures"] = [];
    for (const t of tests) {
        // ai functions are emitted as async (they may await infer/calls),
        // so the runner must resolve the result before serializing it.
        const runner = `
const m = require(${JSON.stringify(path.resolve(jsPath))});
const args = ${JSON.stringify(t.args)};
Promise.resolve(m.solve(...args)).then(
    (result) => process.stdout.write(JSON.stringify(result)),
    (err) => { console.error(String(err)); process.exit(1); }
);`
        const r = cp.spawnSync("node", ["-e", runner], {
            encoding: "utf-8",
            timeout: 5000,
            cwd: process.cwd(),
        });
        if (r.status === null && r.signal === "SIGTERM") {
            failures.push({ args: t.args, expected: t.expected, actual: "(no result)", timeout: true });
            continue;
        }
        let actual: unknown;
        try {
            actual = JSON.parse((r.stdout || "").trim());
        } catch {
            failures.push({ args: t.args, expected: t.expected, actual: (r.stderr || r.stdout || "(no result)").slice(0, 200) });
            continue;
        }
        if (JSON.stringify(actual) !== JSON.stringify(t.expected)) {
            failures.push({ args: t.args, expected: t.expected, actual: JSON.stringify(actual) });
        }
    }
    return { passed: failures.length === 0, failures };
}

// ---- reporting ----

function summarize(results: TaskResult[], langs: Lang[]): BenchmarkReport["summary"] {
    const summary = {} as BenchmarkReport["summary"];
    for (const lang of langs) {
        const rs = results.filter((r) => r.lang === lang);
        const passed = rs.filter((r) => r.passed);
        const toPass = passed.map((r) => r.attempts.length);
        summary[lang] = {
            tasks: rs.length,
            firstShotCompileRate: rs.length ? rs.filter((r) => r.firstShotCompiled).length / rs.length : 0,
            firstShotPassRate: rs.length ? rs.filter((r) => r.firstShotPassed).length / rs.length : 0,
            passRate: rs.length ? passed.length / rs.length : 0,
            meanAttemptsToPass: toPass.length
                ? toPass.reduce((a, b) => a + b, 0) / toPass.length
                : null,
            totalTokens: rs.reduce((a, r) => a + (r.totalTokens ?? 0), 0) || undefined,
        };
    }
    return summary;
}

export function formatMarkdown(report: BenchmarkReport): string {
    const lines: string[] = [];
    lines.push(`# ai vs TypeScript — authoring benchmark`);
    lines.push("");
    lines.push(`- Provider: \`${report.provider}\``);
    lines.push(`- Max attempts per task (first shot + repairs): ${report.maxAttempts}`);
    lines.push(`- Timestamp: ${report.timestamp}`);
    lines.push("- Scoring: behavioral tests withheld from the prompt (not compilation alone); the repair loop feeds structured errors and failing cases back to the model.");
    lines.push("- Tasks avoid infer<T> entirely, so embedded-inference randomness cannot pollute authoring metrics.");
    lines.push("");
    lines.push("| Task | ai | ts | ai first-shot | ts first-shot |");
    lines.push("|---|---|---|---|---|");
    const taskIds = [...new Set(report.results.map((r) => r.taskId))];
    for (const taskId of taskIds) {
        const ai = report.results.find((r) => r.taskId === taskId && r.lang === "ai");
        const tsr = report.results.find((r) => r.taskId === taskId && r.lang === "ts");
        const cell = (r?: TaskResult) =>
            r ? (r.passed ? `pass (${r.attempts.length} attempt${r.attempts.length > 1 ? "s" : ""})` : "FAIL") : "—";
        const fs = (r?: TaskResult) => (r ? (r.firstShotPassed ? "pass" : r.firstShotCompiled ? "compiled" : "no") : "—");
        lines.push(`| ${taskId} | ${cell(ai)} | ${cell(tsr)} | ${fs(ai)} | ${fs(tsr)} |`);
    }
    lines.push("");
    lines.push("## Summary");
    lines.push("");
    const s = report.summary;
    lines.push("| Metric | ai | ts |");
    lines.push("|---|---|---|");
    lines.push(`| first-shot compile rate | ${fmtRate(s.ai?.firstShotCompileRate)} | ${fmtRate(s.ts?.firstShotCompileRate)} |`);
    lines.push(`| first-shot pass rate | ${fmtRate(s.ai?.firstShotPassRate)} | ${fmtRate(s.ts?.firstShotPassRate)} |`);
    lines.push(`| overall pass rate | ${fmtRate(s.ai?.passRate)} | ${fmtRate(s.ts?.passRate)} |`);
    lines.push(
        `| mean attempts to pass | ${s.ai?.meanAttemptsToPass != null ? s.ai.meanAttemptsToPass.toFixed(2) : "n/a"} | ${s.ts?.meanAttemptsToPass != null ? s.ts.meanAttemptsToPass.toFixed(2) : "n/a"} |`
    );
    lines.push(`| total tokens | ${s.ai?.totalTokens ?? "n/a"} | ${s.ts?.totalTokens ?? "n/a"} |`);
    return lines.join("\n");
}

function fmtRate(rate: number | undefined): string {
    if (rate === undefined) return "—";
    return `${Math.round(rate * 100)}%`;
}
