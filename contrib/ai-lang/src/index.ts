#!/usr/bin/env node
import * as fs from "fs";
import * as path from "path";
import * as cp from "child_process";
import * as ts from "typescript";
import { Lexer } from "./lexer";
import { Parser } from "./parser";
import { Transpiler } from "./transpiler";
import { ManifestGenerator } from "./manifest";
import { loadProject } from "./project";
import { formatAI } from "./formatter";
import { AIError, ErrorCodes } from "./errors";
import * as AST from "./ast";

/**
 * Type-check a generated .ts file by compiling it with the TypeScript
 * compiler API. This is what makes "statically typed" real: aic fails
 * (exit 1, structured error) if the generated program does not type-check.
 *
 * Each error is rendered in the shared CIOS diagnostic shape
 * `file:line:col: TSxxxx: message` so other tooling (editors, the
 * cross-language parity harness) can parse it.
 */
export function typeCheckGenerated(file: string): { ok: boolean; errors: string[] } {
    const program = ts.createProgram([file], {
        strict: true,
        noEmit: true,
        target: ts.ScriptTarget.ES2020,
        module: ts.ModuleKind.CommonJS,
        esModuleInterop: true,
        skipLibCheck: true,
    });
    const diags = ts.getPreEmitDiagnostics(program).filter(
        (d) => d.category === ts.DiagnosticCategory.Error
    );
    return {
        ok: diags.length === 0,
        errors: diags.map((d) => {
            const msg = ts.flattenDiagnosticMessageText(d.messageText, " ");
            if (d.file && d.start !== undefined) {
                const pos = d.file.getLineAndCharacterOfPosition(d.start);
                return `${d.file.fileName}:${pos.line + 1}:${pos.character + 1}: TS${d.code}: ${msg}`;
            }
            return `TS${d.code}: ${msg}`;
        }),
    };
}

// Set by main() before compiling so the top-level error handler can render
// the shared one-line diagnostic form (file:line:col: CODE: message).
let currentFile = "";
// "json" | "text", kept as string so TS does not narrow it to the
// initializer across the function boundary in the catch handler below.
let diagFormat = "json";

function printUsage(): void {
    console.error(`Usage:
  aic <file.ai>                  transpile + type-check a single file
  aic fmt [--check] <file.ai>... format files in place (--check: exit 1 if any need formatting)
  aic lint <file.ai>...          run the linter (balanced delimiters, strings, banned && / ||)
  aic build <entry.ai>           project build: check entry + its imports together
  aic --help                     this help

Options:
  --diagnostics=text|json        error output format (default: json). text renders
                                 the shared diagnostic shape: file:line:col: CODE: message`);
}

function parseDiagFlag(args: string[]): string[] {
    const rest: string[] = [];
    for (const a of args) {
        if (a.startsWith("--diagnostics=")) {
            const v = a.split("=", 2)[1];
            if (v === "text" || v === "json") diagFormat = v;
            else {
                console.error(`unknown --diagnostics value '${v}' (want text or json)`);
                process.exit(1);
            }
        } else {
            rest.push(a);
        }
    }
    return rest;
}

function failJson(payload: object): never {
    console.error(JSON.stringify(payload, null, 2));
    process.exit(1);
}

function failAIError(e: AIError): never {
    if (diagFormat === "text") {
        const loc = e.line > 0 ? `${currentFile}:${e.line}:${e.column}: ` : `${currentFile}: `;
        console.error(`${loc}${e.code}: ${e.message}`);
    } else {
        console.error(JSON.stringify(e.toJSON(), null, 2));
    }
    process.exit(1);
}

function compileFile(filePath: string): void {
    currentFile = filePath;
    if (!filePath.endsWith(".ai") && !filePath.endsWith(".ail")) {
        if (diagFormat === "text") {
            console.error(`${filePath}: ${ErrorCodes.INTERNAL}: Source file must end with .ai or .ail`);
            process.exit(1);
        }
        failJson({
            code: ErrorCodes.INTERNAL,
            message: "Source file must end with .ai or .ail"
        });
    }

    const source = fs.readFileSync(filePath, "utf-8");
    const lexer = new Lexer(source, filePath);
    const tokens = lexer.tokenize();

    const parser = new Parser(tokens, filePath);
    const ast = parser.parseProgram();

    // Single-file mode ignores local imports: warn so the user knows to
    // use `aic build` for multi-file projects instead of getting a
    // confusing "cannot find name" from the type checker.
    const localImports = ast.imports.filter((i) => i.path[0] !== "std");
    if (localImports.length > 0) {
        console.error(
            `warning: ${filePath} imports ${localImports.map((i) => i.path.join("::")).join(", ")} ` +
            `— single-file mode checks this file alone; use 'aic build ${filePath}' to check the project together`
        );
    }

    emitAndCheck(ast, source, filePath);
}

/** `aic build <entry.ai>` — project build (A4): entry + imports, checked together. */
function runBuild(args: string[]): void {
    if (args.length !== 1) {
        console.error("usage: aic build <entry.ai>");
        process.exit(1);
    }
    const entry = args[0];
    currentFile = entry;
    if (!entry.endsWith(".ai") && !entry.endsWith(".ail")) {
        console.error(`${entry}: ${ErrorCodes.INTERNAL}: entry point must end with .ai or .ail`);
        process.exit(1);
    }
    const project = loadProject(entry);
    const source = fs.readFileSync(project.entry, "utf-8");
    console.log(`Building ${project.modules.length} module(s): ${project.modules.map((m) => path.relative(process.cwd(), m.file)).join(", ")}`);
    emitAndCheck(project.program, source, project.entry, project.modules.map((m) => m.file));
}

/** Shared by single-file compile and project builds: transpile, manifest, type-check. */
function emitAndCheck(ast: AST.Program, source: string, filePath: string, modules?: string[]): void {
    const transpiler = new Transpiler(ast, filePath);
    const tsOutput = transpiler.transpile();

    const outPath = filePath.replace(/\.(ai|ail)$/, ".ts");
    fs.writeFileSync(outPath, tsOutput, "utf-8");
    console.log(`Transpiled to ${outPath}`);

    const manifest = new ManifestGenerator(ast, source, filePath, modules);
    const manifestPath = filePath.replace(/\.(ai|ail)$/, ".ai.build.json");
    fs.writeFileSync(manifestPath, JSON.stringify(manifest.generate(), null, 2), "utf-8");
    console.log(`Manifest written to ${manifestPath}`);

    const check = typeCheckGenerated(outPath);
    if (!check.ok) {
        if (diagFormat === "text") {
            for (const err of check.errors) console.error(err);
            process.exit(1);
        }
        failJson({
            code: ErrorCodes.TYPECHECK_FAILED,
            message: "Generated TypeScript failed type checking",
            errors: check.errors
        });
    }
    console.log("Type check passed");
}

/** `aic fmt [--check] <file.ai>...` — canonical formatting, in place. */
function runFmt(args: string[]): void {
    const check = args.includes("--check");
    const files = args.filter((a) => a !== "--check");
    if (files.length === 0) {
        console.error("usage: aic fmt [--check] <file.ai>...");
        process.exit(1);
    }
    let rc = 0;
    for (const f of files) {
        const src = fs.readFileSync(f, "utf-8");
        const out = formatAI(src, f);
        if (check) {
            if (out !== src) {
                console.error(`${f}: needs formatting`);
                rc = 1;
            }
        } else if (out !== src) {
            fs.writeFileSync(f, out, "utf-8");
            console.log(`formatted ${f}`);
        }
    }
    process.exit(rc);
}

function lintBinaryPath(): string {
    // dist/src/index.js -> package root -> dist/lint
    return path.join(__dirname, "..", "..", "dist", "lint");
}

function ensureLintBinary(): string {
    const bin = lintBinaryPath();
    if (fs.existsSync(bin)) return bin;
    // Not built by `npm run build` yet: build it on demand.
    const root = path.join(__dirname, "..", "..");
    const src = path.join(root, "linter.c");
    const cc = process.env.CC || "cc";
    const r = cp.spawnSync(cc, ["-std=c11", "-O2", "-DAI_LANG_LINT_CLI", "-o", bin, src], {
        encoding: "utf-8",
    });
    if (r.status !== 0) {
        throw new AIError(
            ErrorCodes.INTERNAL,
            `could not build the linter (cc failed): ${r.stderr || String(r.error || "unknown error")}`,
            0, 0,
            "a working C compiler",
            "",
            "Run `npm run build` (which builds dist/lint) or install cc"
        );
    }
    return bin;
}

/** `aic lint <file.ai>...` — the C linter; diagnostics go to stderr. */
function runLint(args: string[]): void {
    if (args.length === 0) {
        console.error("usage: aic lint <file.ai>...");
        process.exit(1);
    }
    const bin = ensureLintBinary();
    const r = cp.spawnSync(bin, args, { stdio: "inherit" });
    process.exit(r.status ?? 1);
}

function main() {
    const rawArgs = parseDiagFlag(process.argv.slice(2));
    if (rawArgs.length === 0) {
        printUsage();
        process.exit(1);
    }

    const cmd = rawArgs[0];
    if (cmd === "--help" || cmd === "help") {
        printUsage();
        process.exit(0);
    }
    if (cmd === "fmt") {
        runFmt(rawArgs.slice(1));
        return;
    }
    if (cmd === "lint") {
        runLint(rawArgs.slice(1));
        return;
    }
    if (cmd === "build") {
        runBuild(rawArgs.slice(1));
        return;
    }

    compileFile(cmd);
}

if (require.main === module) {
    try {
        main();
    } catch (e) {
        if (e instanceof AIError) {
            failAIError(e);
        } else {
            if (diagFormat === "text") {
                console.error(`${currentFile || "aic"}: ${ErrorCodes.INTERNAL}: Internal error: ${String(e)}`);
            } else {
                console.error(JSON.stringify({
                    code: ErrorCodes.INTERNAL,
                    message: "Internal error",
                    detail: String(e)
                }, null, 2));
            }
            process.exit(1);
        }
    }
}
