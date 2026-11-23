import * as crypto from "crypto";
import * as AST from "./ast";
import { deriveJsonSchema } from "./schema";

export class ManifestGenerator {
    constructor(
        private ast: AST.Program,
        private source: string,
        private file: string,
        // For project builds (aic build): the files that were merged.
        private modules?: string[]
    ) {}

    generate(): object {
        const sourceHash =
            "sha256:" + crypto.createHash("sha256").update(this.source).digest("hex");

        const inferCalls: object[] = [];
        const effectsSet = new Set<string>();

        for (const fn of this.ast.functions) {
            for (const eff of fn.effects) effectsSet.add(eff);
            this.collectInferCalls(fn, inferCalls);
        }

        return {
            ai_version: "1.1.0",
            source: this.file,
            source_hash: sourceHash,
            ...(this.modules ? { modules: this.modules } : {}),
            infer_calls: inferCalls,
            effects: Array.from(effectsSet).sort(),
            unsafe_blocks: 0
        };
    }

    private collectInferCalls(fn: AST.FnDecl, out: object[]): void {
        for (const stmt of fn.body) {
            this.walkStmt(fn.name, stmt, out);
        }
    }

    private walkStmt(fnName: string, s: AST.Stmt, out: object[]): void {
        switch (s.kind) {
            case "let":
            case "var":
                this.walkExpr(fnName, s.value, out);
                break;
            case "assign":
            case "return":
            case "expr":
                this.walkExpr(fnName, s.value, out);
                break;
            case "if":
                this.walkExpr(fnName, s.cond, out);
                for (const st of s.then) this.walkStmt(fnName, st, out);
                if (s.else) for (const st of s.else) this.walkStmt(fnName, st, out);
                break;
            case "while":
                this.walkExpr(fnName, s.cond, out);
                for (const st of s.body) this.walkStmt(fnName, st, out);
                break;
            case "for":
                this.walkExpr(fnName, s.iterable, out);
                for (const st of s.body) this.walkStmt(fnName, st, out);
                break;
        }
    }

    private walkExpr(fnName: string, e: AST.Expr, out: object[]): void {
        if (e.kind === "infer") {
            const struct = this.ast.structs.find((s) => s.name === e.typeName);
            const promptArg = e.args.find((a) => a.name === "prompt");
            out.push({
                fn: fnName,
                schema: e.typeName,
                schema_definition: struct ? deriveJsonSchema(struct, new Map(this.ast.structs.map((s) => [s.name, s]))) : null,
                prompt_template:
                    promptArg && promptArg.value.kind === "string"
                        ? promptArg.value.value
                        : "<dynamic>"
            });
            return;
        }
        if (e.kind === "call" || e.kind === "qualified") {
            for (const a of e.args) this.walkExpr(fnName, a.value, out);
            return;
        }
        if (e.kind === "struct_literal") {
            for (const f of e.fields) this.walkExpr(fnName, f.value, out);
            return;
        }
        if (e.kind === "list_literal") {
            for (const el of e.elements) this.walkExpr(fnName, el, out);
            return;
        }
        if (e.kind === "member") {
            this.walkExpr(fnName, e.object, out);
            return;
        }
        if (e.kind === "binary") {
            this.walkExpr(fnName, e.left, out);
            this.walkExpr(fnName, e.right, out);
            return;
        }
        if (e.kind === "unary") {
            this.walkExpr(fnName, e.operand, out);
            return;
        }
        if (e.kind === "ok" || e.kind === "err" || e.kind === "some") {
            this.walkExpr(fnName, e.value, out);
        }
    }
}
