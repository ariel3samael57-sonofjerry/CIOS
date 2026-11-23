// Self-debug runtime with verification (merged from Drive 1.1.0, rewired).
//
// The Drive version called `inferRuntime`, a declared-but-never-
// implemented function, and "verified" a patch with a placeholder
// string check — the shipped loop could neither generate nor verify
// anything. The merged version:
//   - generates patches through the real implementation engine
//     (cios-model / llm CLI, see engine.ts), and
//   - verifies a patch by compiling the patched file with the REAL
//     aic compiler (lexer + parser + transpiler + tsc type check).
//
// The experience log (.ai-experience.jsonl API) is unchanged so the
// feature store's ranking keeps working.

import * as fs from "fs";
import * as path from "path";
import { AIError } from "../errors";
import { callModel } from "./engine";
import { Lexer } from "../lexer";
import { Parser } from "../parser";
import { Transpiler } from "../transpiler";
import { typeCheckGenerated } from "../index";

export interface DebugContext {
    source: string;
    snippets: string[];
    manifest: unknown;
    filePath: string;
}

export interface SelfDebugResult {
    patch: string;
    attempts: number;
    success: boolean;
    verified: boolean;
    experienceEntry: unknown;
}

const SELF_DEBUG_PROMPT = `You are an expert debugger for the ai programming language (statically typed, C-like syntax, infer<T> primitive, effects).
Given the failing code, exact error, and context, produce a minimal corrected source that fixes the error while preserving intent.
Return ONLY the full corrected source file content, with no explanation and no fences.`;

export function defaultExperienceLogPath(): string {
    return path.join(__dirname, "..", "..", "..", "evolution", "experience.jsonl");
}

/** Compile .ai source with the real compiler; true iff it type-checks. */
export function tryCompile(source: string, filePath: string): boolean {
    try {
        const tokens = new Lexer(source, filePath).tokenize();
        const ast = new Parser(tokens, filePath).parseProgram();
        const out = new Transpiler(ast, filePath).transpile();
        const tmp = filePath.replace(/\.ai$/, "") + ".debug-check.ts";
        fs.writeFileSync(tmp, out);
        try {
            return typeCheckGenerated(tmp).ok;
        } finally {
            fs.unlinkSync(tmp);
        }
    } catch {
        return false;
    }
}

export async function selfDebug(
    failingCode: string,
    error: AIError,
    context: DebugContext,
    maxRetries = 5,
    logPath: string = defaultExperienceLogPath()
): Promise<SelfDebugResult> {
    let attempts = 0;
    let lastPatch = failingCode;
    let verified = false;

    while (attempts < maxRetries) {
        attempts++;
        let reply: string;
        try {
            reply = callModel(
                [
                    SELF_DEBUG_PROMPT,
                    "",
                    `Failing code (${context.filePath}):`,
                    failingCode,
                    "",
                    `Error: ${error.code || "UNKNOWN"}: ${error.message} (line ${error.line || 0}, col ${error.column || 0})`,
                    "",
                    `Context snippets:`,
                    context.snippets.join("\n---\n"),
                ].join("\n"),
                4096
            );
        } catch {
            continue;
        }
        // The model may wrap the source in a fence; unwrap it.
        const fence = /```(?:ai)?\s*\n([\s\S]*?)\n?```/.exec(reply);
        lastPatch = fence ? fence[1] : reply;
        if (lastPatch.trim().length === 0) continue;

        // Verification: real compile of the patched source.
        if (tryCompile(lastPatch, context.filePath)) {
            verified = true;
            break;
        }
    }

    const entry = {
        timestamp: new Date().toISOString(),
        file: context.filePath,
        errorCode: error.code,
        errorMessage: error.message,
        attempts,
        success: verified,
        verified,
        patchLength: lastPatch.length,
    };
    appendExperienceLog(entry, logPath);

    return {
        patch: lastPatch,
        attempts,
        success: verified,
        verified,
        experienceEntry: entry,
    };
}

export function appendExperienceLog(entry: unknown, logPath = defaultExperienceLogPath()) {
    fs.mkdirSync(path.dirname(logPath), { recursive: true });
    fs.appendFileSync(logPath, JSON.stringify(entry) + "\n");
}

export function readExperienceLog(logPath = defaultExperienceLogPath()): Record<string, unknown>[] {
    if (!fs.existsSync(logPath)) return [];
    return fs
        .readFileSync(logPath, "utf8")
        .trim()
        .split("\n")
        .filter(Boolean)
        .map((line) => JSON.parse(line) as Record<string, unknown>);
}
