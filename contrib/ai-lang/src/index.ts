#!/usr/bin/env node
import * as fs from "fs";
import * as ts from "typescript";
import { Lexer } from "./lexer";
import { Parser } from "./parser";
import { Transpiler } from "./transpiler";
import { ManifestGenerator } from "./manifest";
import { AIError, ErrorCodes } from "./errors";

/**
 * Type-check a generated .ts file by compiling it with the TypeScript
 * compiler API. This is what makes "statically typed" real: aic fails
 * (exit 1, structured error) if the generated program does not type-check.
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
            const loc =
                d.file && d.start !== undefined
                    ? ` (${d.file.fileName}:${d.file.getLineAndCharacterOfPosition(d.start).line + 1})`
                    : "";
            return ts.flattenDiagnosticMessageText(d.messageText, " ") + loc;
        }),
    };
}

function main() {
    const args = process.argv.slice(2);
    if (args.length === 0) {
        console.error("Usage: aic <file.ai>");
        process.exit(1);
    }

    const filePath = args[0];
    if (!filePath.endsWith(".ai") && !filePath.endsWith(".ail")) {
        console.error(JSON.stringify({
            code: ErrorCodes.INTERNAL,
            message: "Source file must end with .ai or .ail"
        }, null, 2));
        process.exit(1);
    }

    const source = fs.readFileSync(filePath, "utf-8");
    const lexer = new Lexer(source, filePath);
    const tokens = lexer.tokenize();

    const parser = new Parser(tokens, filePath);
    const ast = parser.parseProgram();

    const transpiler = new Transpiler(ast, filePath);
    const tsOutput = transpiler.transpile();

    const outPath = filePath.replace(/\.(ai|ail)$/, ".ts");
    fs.writeFileSync(outPath, tsOutput, "utf-8");
    console.log(`Transpiled to ${outPath}`);

    const manifest = new ManifestGenerator(ast, source, filePath);
    const manifestPath = filePath.replace(/\.(ai|ail)$/, ".ai.build.json");
    fs.writeFileSync(manifestPath, JSON.stringify(manifest.generate(), null, 2), "utf-8");
    console.log(`Manifest written to ${manifestPath}`);

    const check = typeCheckGenerated(outPath);
    if (!check.ok) {
        console.error(JSON.stringify({
            code: ErrorCodes.TYPECHECK_FAILED,
            message: "Generated TypeScript failed type checking",
            errors: check.errors
        }, null, 2));
        process.exit(1);
    }
    console.log("Type check passed");
}

if (require.main === module) {
    try {
        main();
    } catch (e) {
        if (e instanceof AIError) {
            console.error(JSON.stringify(e.toJSON(), null, 2));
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
