import * as fs from "fs";
import * as path from "path";
import * as AST from "./ast";
import { Lexer } from "./lexer";
import { Parser } from "./parser";
import { AIError, ErrorCodes } from "./errors";

/**
 * Project (multi-file) builds (A4).
 *
 * `aic build <entry.ai>` loads the entry file plus every module it
 * imports, transitively, and checks them together as one program:
 * cross-file calls, struct references, and effect propagation all work,
 * because the merged program goes through the same Transpiler as a
 * single file.
 *
 * Module resolution:
 *   - `import foo;`            -> foo.ai next to the importing file
 *   - `import foo::bar;`       -> foo/bar.ai next to the importing file
 *   - `import std::io;`        -> the built-in stdlib (no file; only
 *                                 `std::io` exists for now — anything
 *                                 else under std:: is AI0033)
 *
 * A project is ONE namespace: a struct or function name defined in two
 * modules is a duplicate definition (AI0034). Circular imports are
 * rejected (AI0033). Missing modules are AI0033.
 */

export interface LoadedModule {
    file: string;
    program: AST.Program;
}

export interface LoadedProject {
    entry: string;
    modules: LoadedModule[]; // entry first, then imports in discovery order
    program: AST.Program;    // merged: all structs + functions, one namespace
}

const STDLIB_MODULES = new Set(["io"]);

function moduleNotFound(what: string, tried: string, file: string): AIError {
    return new AIError(
        ErrorCodes.MODULE_NOT_FOUND,
        `module '${what}' not found (looked for ${tried})`,
        0, 0,
        "an existing .ai file",
        tried,
        `Create ${tried}, or fix the import in ${file}`
    );
}

/**
 * Resolve one import to a file path, or null for stdlib imports.
 * `fromFile` is the file containing the import; modules resolve
 * relative to its directory.
 */
export function resolveImport(fromFile: string, importPath: string[]): string | null {
    if (importPath[0] === "std") {
        const mod = importPath[1];
        if (!mod || !STDLIB_MODULES.has(mod)) {
            throw new AIError(
                ErrorCodes.MODULE_NOT_FOUND,
                `unknown stdlib module 'std::${mod ?? ""}'`,
                0, 0,
                "std::io",
                importPath.join("::"),
                "v0.1 ships only the io stdlib module (io::println, io::print)"
            );
        }
        return null;
    }
    const rel = path.join(...importPath) + ".ai";
    const candidate = path.join(path.dirname(fromFile), rel);
    if (!fs.existsSync(candidate)) {
        throw moduleNotFound(importPath.join("::"), candidate, fromFile);
    }
    return candidate;
}

function parseFile(file: string): AST.Program {
    const source = fs.readFileSync(file, "utf-8");
    const tokens = new Lexer(source, file).tokenize();
    return new Parser(tokens, file).parseProgram();
}

export function loadProject(entryFile: string): LoadedProject {
    const entryAbs = path.resolve(entryFile);
    if (!fs.existsSync(entryAbs)) {
        throw moduleNotFound(path.basename(entryAbs), entryAbs, "(entry point)");
    }

    const modules: LoadedModule[] = [];
    const visited = new Set<string>();
    const stack: string[] = [];

    const load = (file: string): void => {
        const abs = path.resolve(file);
        if (stack.includes(abs)) {
            const cycle = [...stack.slice(stack.indexOf(abs)), abs]
                .map((f) => path.basename(f))
                .join(" -> ");
            throw new AIError(
                ErrorCodes.MODULE_NOT_FOUND,
                `circular import: ${cycle}`,
                0, 0,
                "an acyclic import graph",
                cycle,
                "Break the cycle — move the shared declarations into their own module"
            );
        }
        if (visited.has(abs)) return;
        visited.add(abs);
        stack.push(abs);
        const program = parseFile(abs);
        modules.push({ file: abs, program });
        for (const imp of program.imports) {
            const resolved = resolveImport(abs, imp.path);
            if (resolved) load(resolved);
        }
        stack.pop();
    };

    load(entryAbs);

    // Merge into one program; duplicate names across modules are errors.
    const merged: AST.Program = { imports: [], structs: [], functions: [] };
    const structOwners = new Map<string, string>();
    const fnOwners = new Map<string, string>();
    for (const m of modules) {
        for (const s of m.program.structs) {
            const owner = structOwners.get(s.name);
            if (owner) {
                throw new AIError(
                    ErrorCodes.DUPLICATE_DEFINITION,
                    `struct '${s.name}' is defined in both ${owner} and ${m.file}`,
                    0, 0,
                    "one definition per name in a project",
                    s.name,
                    "Rename one of the definitions — a project is a single namespace"
                );
            }
            structOwners.set(s.name, m.file);
            merged.structs.push(s);
        }
        for (const fn of m.program.functions) {
            const owner = fnOwners.get(fn.name);
            if (owner) {
                throw new AIError(
                    ErrorCodes.DUPLICATE_DEFINITION,
                    `function '${fn.name}' is defined in both ${owner} and ${m.file}`,
                    0, 0,
                    "one definition per name in a project",
                    fn.name,
                    "Rename one of the definitions — a project is a single namespace"
                );
            }
            fnOwners.set(fn.name, m.file);
            merged.functions.push(fn);
        }
        merged.imports.push(...m.program.imports);
    }

    return { entry: entryAbs, modules, program: merged };
}
