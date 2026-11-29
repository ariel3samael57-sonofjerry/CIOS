import * as AST from "./ast";
import { AIError, ErrorCodes } from "./errors";
import { deriveJsonSchema } from "./schema";

const AI_VERSION = "1.1.0";

export class Transpiler {
    private structMap: Map<string, AST.StructDecl> = new Map();
    private userFns: Set<string> = new Set();
    private fnDecls: Map<string, AST.FnDecl> = new Map();
    private lines: string[] = [];
    private requiredEffects: Map<string, Set<string>> = new Map();
    // Scoped type environment for the function currently being emitted.
    // Each block (fn body, if/while/for body) pushes one scope; let/var
    // declarations and for-loop variables are recorded so typeOf() can
    // resolve identifiers. This is what backs the for/in List check (A1)
    // and the Int/Float split (A3); the generated TS is still checked by
    // tsc, which remains the final authority.
    private scopes: Map<string, AST.TypeExpr>[] = [];
    // Return type expected by the innermost function/lambda being checked.
    // checkFn pushes the enclosing fn's return type; checkLambda pushes
    // the lambda's (inferred) return type, so `return` inside a lambda
    // body is checked against the lambda, not the enclosing function.
    private returnTypeStack: AST.TypeExpr[] = [];
    // Depth of lambda bodies being checked. User-function calls and
    // infer<T> are async, so they are rejected inside a lambda body
    // (lambdas emit synchronous arrow functions).
    private inLambda = 0;

    private pushScope(): void {
        this.scopes.push(new Map());
    }

    private popScope(): void {
        this.scopes.pop();
    }

    private declare(name: string, type: AST.TypeExpr): void {
        this.scopes[this.scopes.length - 1].set(name, type);
    }

    private lookup(name: string): AST.TypeExpr | undefined {
        for (let i = this.scopes.length - 1; i >= 0; i--) {
            const t = this.scopes[i].get(name);
            if (t) return t;
        }
        return undefined;
    }

    /** Human-readable form of a type, for error messages. */
    private describeType(t: AST.TypeExpr): string {
        if (t.name === "Unit") return "()";
        const args = t.args.length > 0 ? `<${t.args.map((a) => this.describeType(a)).join(", ")}>` : "";
        return t.name + args + (t.nullable ? "?" : "");
    }

    /**
     * Infer the ai type of an expression from the current scope, or
     * undefined when it cannot be determined statically (unknown
     * identifiers, calls to undeclared functions, null). Callers must
     * treat undefined as "unknown, let tsc decide" — never as an error.
     */
    private typeOf(e: AST.Expr): AST.TypeExpr | undefined {
        switch (e.kind) {
            case "number":
                return { name: e.value.includes(".") ? "Float" : "Int", args: [], nullable: false };
            case "string":
                return { name: "String", args: [], nullable: false };
            case "bool":
                return { name: "Bool", args: [], nullable: false };
            case "unit":
                return { name: "Unit", args: [], nullable: false };
            // Null is its own type: assignable only to nullable types and
            // Option<T> (see isAssignable). None is the Option null.
            case "null":
            case "none":
                return { name: "Null", args: [], nullable: false };
            case "ident":
                return this.lookup(e.name);
            case "member": {
                const obj = this.typeOf(e.object);
                if (!obj) return undefined;
                if (obj.name === "Result") {
                    if (e.name === "ok") return { name: "Bool", args: [], nullable: false };
                    if (e.name === "value") return obj.args[0];
                    if (e.name === "error") return obj.args[1];
                    return undefined;
                }
                const struct = this.structMap.get(obj.name);
                if (!struct) return undefined;
                return struct.fields.find((f) => f.name === e.name)?.type;
            }
            case "call": {
                const decl = this.fnDecls.get(e.callee);
                if (decl) return decl.returnType;
                // Calling a variable that holds a lambda: the return type
                // is the last argument of its Fn<...> type.
                const vt = this.lookup(e.callee);
                if (vt && vt.name === "Fn" && vt.args.length >= 1) {
                    return vt.args[vt.args.length - 1];
                }
                return undefined;
            }
            case "lambda":
                return this.lambdaFnType(e);
            case "qualified":
                if (this.isIoPath(e.path)) return { name: "Unit", args: [], nullable: false };
                return undefined;
            case "struct_literal":
                return { name: e.name, args: [], nullable: false };
            case "list_literal": {
                // List<T> when every element has the same known type; the
                // empty literal and mixed/unknown elements are left to tsc.
                if (e.elements.length === 0) return undefined;
                const first = this.typeOf(e.elements[0]);
                if (!first) return undefined;
                for (const el of e.elements.slice(1)) {
                    const t = this.typeOf(el);
                    if (!t || this.describeType(t) !== this.describeType(first)) return undefined;
                }
                return { name: "List", args: [first], nullable: false };
            }
            case "infer":
                return {
                    name: "Result",
                    args: [
                        { name: e.typeName, args: [], nullable: false },
                        { name: "AIError", args: [], nullable: false },
                    ],
                    nullable: false,
                };
            case "binary": {
                if (e.op === "and" || e.op === "or" || e.op === "==" || e.op === "!=") {
                    return { name: "Bool", args: [], nullable: false };
                }
                const lt = this.typeOf(e.left);
                const rt = this.typeOf(e.right);
                if (!lt || !rt) return undefined;
                if (lt.name === rt.name && (lt.name === "Int" || lt.name === "Float")) return lt;
                return undefined;
            }
            case "unary": {
                if (e.op === "not") return { name: "Bool", args: [], nullable: false };
                return this.typeOf(e.operand);
            }
            // Ok/Err/Some leave the unknown side as "Unknown", which is
            // compatible with anything (see typesCompatible): Ok(()) in a
            // main returning Result<(), Error> must not be flagged just
            // because the error type is not spelled out here.
            case "ok": {
                const inner = this.typeOf(e.value);
                return {
                    name: "Result",
                    args: [inner ?? { name: "Unknown", args: [], nullable: false },
                           { name: "Unknown", args: [], nullable: false }],
                    nullable: false,
                };
            }
            case "err": {
                const inner = this.typeOf(e.value);
                return {
                    name: "Result",
                    args: [{ name: "Unknown", args: [], nullable: false },
                           inner ?? { name: "Unknown", args: [], nullable: false }],
                    nullable: false,
                };
            }
            case "some": {
                const inner = this.typeOf(e.value);
                return {
                    name: "Option",
                    args: [inner ?? { name: "Unknown", args: [], nullable: false }],
                    nullable: false,
                };
            }
        }
    }

    /**
     * Structural type equality, except "Unknown" matches anything (it
     * stands for a type the inference could not pin down, e.g. the error
     * side of Ok(v)). Nullability is significant: Int is not Int?.
     */
    private typesCompatible(a: AST.TypeExpr, b: AST.TypeExpr): boolean {
        if (a.name === "Unknown" || b.name === "Unknown") return true;
        if (a.name !== b.name || a.nullable !== b.nullable) return false;
        if (a.args.length !== b.args.length) return false;
        return a.args.every((arg, i) => this.typesCompatible(arg, b.args[i]));
    }

    /**
     * Whether a value of type `value` may flow into a slot of type
     * `target`. No implicit conversions: Int is not Float and Float is
     * not Int. The only widenings are T into T?, T into Option<T>, and
     * Null into any nullable/Option type. An unknown value type (from
     * typeOf returning undefined) is always allowed — tsc is the backstop.
     */
    private isAssignable(value: AST.TypeExpr | undefined, target: AST.TypeExpr): boolean {
        if (!value) return true;
        if (value.name === "Null") return target.nullable || target.name === "Option";
        if (this.typesCompatible(value, target)) return true;
        if (target.nullable) {
            const base: AST.TypeExpr = { name: target.name, args: target.args, nullable: false };
            if (this.typesCompatible(value, base)) return true;
        }
        if (target.name === "Option" && target.args[0] && this.typesCompatible(value, target.args[0])) return true;
        return false;
    }

    private mismatch(what: string, expected: AST.TypeExpr, got: AST.TypeExpr): AIError {
        return new AIError(
            ErrorCodes.TYPE_MISMATCH,
            `${what}: expected ${this.describeType(expected)}, got ${this.describeType(got)}`,
            0, 0,
            this.describeType(expected),
            this.describeType(got),
            "ai has no implicit conversions — Int and Float (and every other pair) must match exactly"
        );
    }

    // ---- static type checking (A3) ----
    //
    // Runs per function, after the effect validation in emitFn (so effect
    // errors keep their existing precedence) and before emission. It walks
    // the body with its own scope stack — balanced push/pop, independent
    // of the emission scopes. Anything it cannot determine statically is
    // left to tsc; it only rejects what it can prove is wrong.

    private checkFn(f: AST.FnDecl): void {
        this.pushScope();
        this.returnTypeStack.push(f.returnType);
        for (const p of f.params) this.declare(p.name, p.type);
        this.checkStmts(f.body, f);
        this.returnTypeStack.pop();
        this.popScope();
    }

    private checkStmts(stmts: AST.Stmt[], f: AST.FnDecl): void {
        for (const s of stmts) this.checkStmt(s, f);
    }

    private checkStmt(s: AST.Stmt, f: AST.FnDecl): void {
        switch (s.kind) {
            case "let":
            case "var": {
                this.checkExprWithExpected(s.value, s.type, f);
                const got = this.typeOf(s.value);
                if (got && !this.isAssignable(got, s.type)) {
                    throw this.mismatch(`initializer for '${s.name}'`, s.type, got);
                }
                this.declare(s.name, s.type);
                break;
            }
            case "assign": {
                this.checkExpr(s.target, f);
                const targetType = this.typeOf(s.target);
                this.checkExprWithExpected(s.value, targetType, f);
                const got = this.typeOf(s.value);
                if (targetType && got && !this.isAssignable(got, targetType)) {
                    throw this.mismatch(`assignment to '${this.describeTarget(s.target)}'`, targetType, got);
                }
                break;
            }
            case "return": {
                const expected = this.returnTypeStack[this.returnTypeStack.length - 1] ?? f.returnType;
                this.checkExprWithExpected(s.value, expected, f);
                const got = this.typeOf(s.value);
                if (got && !this.isAssignable(got, expected)) {
                    throw this.mismatch(`return from '${f.name}'`, expected, got);
                }
                break;
            }
            case "expr":
                this.checkExpr(s.value, f);
                break;
            case "if": {
                this.checkCond(s.cond, f);
                this.pushScope();
                this.checkStmts(s.then, f);
                this.popScope();
                if (s.else) {
                    this.pushScope();
                    this.checkStmts(s.else, f);
                    this.popScope();
                }
                break;
            }
            case "while": {
                this.checkCond(s.cond, f);
                this.pushScope();
                this.checkStmts(s.body, f);
                this.popScope();
                break;
            }
            case "for": {
                this.checkExpr(s.iterable, f);
                this.pushScope();
                const iterType = this.typeOf(s.iterable);
                if (iterType && iterType.name === "List" && iterType.args[0]) {
                    this.declare(s.variable, iterType.args[0]);
                }
                this.checkStmts(s.body, f);
                this.popScope();
                break;
            }
        }
    }

    private describeTarget(t: AST.Expr): string {
        if (t.kind === "ident") return t.name;
        if (t.kind === "member") return `${this.describeTarget(t.object)}.${t.name}`;
        return "?";
    }

    private checkCond(cond: AST.Expr, f: AST.FnDecl): void {
        this.checkExpr(cond, f);
        const t = this.typeOf(cond);
        if (t && t.name !== "Bool" && t.name !== "Unknown") {
            throw this.mismatch("condition", { name: "Bool", args: [], nullable: false }, t);
        }
    }

    /**
     * Check an expression against an expected type. The expected type is
     * what lets a lambda's untyped parameters be inferred: a lambda
     * flowing into a Fn<...> slot takes its parameter types (and its
     * return type, when unannotated) from that slot. Anything that is
     * not a lambda ignores the expected type.
     */
    private checkExprWithExpected(e: AST.Expr, expected: AST.TypeExpr | undefined, f: AST.FnDecl): void {
        if (e.kind === "lambda") {
            this.checkLambda(e, expected, f);
            return;
        }
        this.checkExpr(e, f);
    }

    /** Fn<params..., return> for a lambda whose types are known, else undefined. */
    private lambdaFnType(e: Extract<AST.Expr, { kind: "lambda" }>): AST.TypeExpr | undefined {
        if (e.params.some((p) => !p.type)) return undefined;
        const ret = e.returnType ?? this.inferLambdaReturn(e);
        if (!ret) return undefined;
        return { name: "Fn", args: [...e.params.map((p) => p.type!), ret], nullable: false };
    }

    /** Infer a lambda's return type from its body's return statements. */
    private inferLambdaReturn(e: Extract<AST.Expr, { kind: "lambda" }>): AST.TypeExpr | undefined {
        const types: AST.TypeExpr[] = [];
        let unknown = false;
        const walk = (stmts: AST.Stmt[]): void => {
            for (const s of stmts) {
                if (s.kind === "return") {
                    const t = this.typeOf(s.value);
                    if (!t) unknown = true;
                    else types.push(t);
                } else if (s.kind === "if") {
                    walk(s.then);
                    if (s.else) walk(s.else);
                } else if (s.kind === "while" || s.kind === "for") {
                    walk(s.body);
                }
            }
        };
        walk(e.body);
        if (unknown) return undefined;
        if (types.length === 0) return { name: "Unit", args: [], nullable: false };
        const first = types[0];
        if (types.every((t) => this.describeType(t) === this.describeType(first))) return first;
        return undefined;
    }

    /**
     * Resolve a lambda's types and check its body. Parameter types come
     * from annotations or from the expected Fn<...> type (arity must
     * match); the return type comes from its annotation, the expected
     * type, or inference from the body, in that order. A parameter with
     * no annotation and no context is an error — there is nothing to
     * infer from. Resolved types are written back onto the AST node so
     * typeOf() and emission see them.
     */
    private checkLambda(e: Extract<AST.Expr, { kind: "lambda" }>, expected: AST.TypeExpr | undefined, f: AST.FnDecl): void {
        if (expected && expected.name === "Fn" && expected.args.length >= 1) {
            const params = expected.args.slice(0, -1);
            if (params.length !== e.params.length) {
                const got = this.lambdaFnType(e) ?? { name: "Unknown", args: [], nullable: false };
                throw this.mismatch("lambda", expected, got);
            }
            e.params.forEach((p, i) => {
                if (!p.type) p.type = params[i];
            });
            if (!e.returnType) e.returnType = expected.args[expected.args.length - 1];
        }
        for (const p of e.params) {
            if (!p.type) {
                throw new AIError(
                    ErrorCodes.TYPE_MISMATCH,
                    `cannot infer type of lambda parameter '${p.name}': annotate it or give the lambda a context with a known Fn<...> type`,
                    0, 0,
                    "Fn<...> type or an annotated parameter",
                    p.name,
                    "Write fn(x: Int) ... or assign the lambda to a let with a Fn<Int, ...> type"
                );
            }
        }
        this.pushScope();
        for (const p of e.params) this.declare(p.name, p.type!);
        if (!e.returnType) {
            e.returnType = this.inferLambdaReturn(e);
        }
        this.returnTypeStack.push(e.returnType ?? { name: "Unknown", args: [], nullable: false });
        this.inLambda++;
        try {
            this.checkStmts(e.body, f);
        } finally {
            this.inLambda--;
            this.returnTypeStack.pop();
            this.popScope();
        }
    }

    private checkExpr(e: AST.Expr, f: AST.FnDecl): void {
        switch (e.kind) {
            case "binary": {
                this.checkExpr(e.left, f);
                this.checkExpr(e.right, f);
                const lt = this.typeOf(e.left);
                const rt = this.typeOf(e.right);
                if (!lt || !rt) return;
                if (e.op === "and" || e.op === "or") {
                    if (lt.name !== "Bool" && lt.name !== "Unknown") {
                        throw this.mismatch(`left operand of '${e.op}'`, { name: "Bool", args: [], nullable: false }, lt);
                    }
                    if (rt.name !== "Bool" && rt.name !== "Unknown") {
                        throw this.mismatch(`right operand of '${e.op}'`, { name: "Bool", args: [], nullable: false }, rt);
                    }
                    return;
                }
                if (e.op === "==" || e.op === "!=") {
                    // Null may be compared with anything (nullable checks).
                    if (lt.name === "Null" || rt.name === "Null") return;
                    if (!this.typesCompatible(lt, rt)) {
                        throw this.mismatch(`operands of '${e.op}' must have the same type`, lt, rt);
                    }
                    return;
                }
                // Arithmetic: Int/Int, Float/Float, or String + String.
                if (e.op === "+" && lt.name === "String" && rt.name === "String") return;
                const numeric = (t: AST.TypeExpr) => t.name === "Int" || t.name === "Float";
                if (numeric(lt) && numeric(rt)) {
                    if (lt.name !== rt.name) {
                        throw this.mismatch(`operands of '${e.op}'`, lt, rt);
                    }
                    return;
                }
                if (lt.name !== "Unknown" && rt.name !== "Unknown") {
                    throw this.mismatch(`operands of '${e.op}'`, lt, rt);
                }
                return;
            }
            case "unary": {
                this.checkExpr(e.operand, f);
                const t = this.typeOf(e.operand);
                if (!t || t.name === "Unknown") return;
                if (e.op === "not") {
                    if (t.name !== "Bool") {
                        throw this.mismatch("operand of 'not'", { name: "Bool", args: [], nullable: false }, t);
                    }
                } else if (t.name !== "Int" && t.name !== "Float") {
                    throw this.mismatch("operand of unary '-'", { name: "Int", args: [], nullable: false }, t);
                }
                return;
            }
            case "call": {
                const decl = this.fnDecls.get(e.callee);
                if (decl) {
                    if (this.inLambda > 0) {
                        throw new AIError(
                            ErrorCodes.TYPE_MISMATCH,
                            `lambda body calls async function '${e.callee}': lambdas are synchronous`,
                            0, 0,
                            "a synchronous expression",
                            e.callee,
                            "Move the call out of the lambda or use a named function"
                        );
                    }
                    decl.params.forEach((p, i) => {
                        const arg = e.args[i];
                        if (!arg) return;
                        this.checkExprWithExpected(arg.value, p.type, f);
                        const got = this.typeOf(arg.value);
                        if (got && !this.isAssignable(got, p.type)) {
                            throw this.mismatch(`argument '${p.name}' of '${e.callee}'`, p.type, got);
                        }
                    });
                    for (let i = decl.params.length; i < e.args.length; i++) {
                        this.checkExpr(e.args[i].value, f);
                    }
                    return;
                }
                const vt = this.lookup(e.callee);
                if (vt && vt.name === "Fn" && vt.args.length >= 1) {
                    const params = vt.args.slice(0, -1);
                    e.args.forEach((arg, i) => {
                        const expected = params[i];
                        this.checkExprWithExpected(arg.value, expected, f);
                        if (expected) {
                            const got = this.typeOf(arg.value);
                            if (got && !this.isAssignable(got, expected)) {
                                throw this.mismatch(`argument ${i + 1} of '${e.callee}'`, expected, got);
                            }
                        }
                    });
                    return;
                }
                for (const a of e.args) this.checkExpr(a.value, f);
                return;
            }
            case "lambda":
                this.checkLambda(e, undefined, f);
                return;
            case "qualified":
                for (const a of e.args) this.checkExpr(a.value, f);
                return;
            case "struct_literal": {
                const struct = this.structMap.get(e.name);
                for (const field of e.fields) {
                    const decl = struct?.fields.find((d) => d.name === field.name);
                    if (decl) this.checkExprWithExpected(field.value, decl.type, f);
                    else this.checkExpr(field.value, f);
                }
                if (!struct) return;
                for (const field of e.fields) {
                    const decl = struct.fields.find((d) => d.name === field.name);
                    if (!decl) continue; // unknown field: AI0024 at emit time
                    const got = this.typeOf(field.value);
                    if (got && !this.isAssignable(got, decl.type)) {
                        throw this.mismatch(`field '${field.name}' of '${e.name}'`, decl.type, got);
                    }
                }
                return;
            }
            case "list_literal": {
                for (const el of e.elements) this.checkExpr(el, f);
                // Mixed known element types are a mismatch (Int vs Float
                // included); tsc is the backstop for anything subtler.
                const first = e.elements.length > 0 ? this.typeOf(e.elements[0]) : undefined;
                if (first) {
                    for (const el of e.elements.slice(1)) {
                        const t = this.typeOf(el);
                        if (t && !this.typesCompatible(first, t)) {
                            throw this.mismatch("list literal elements must have the same type", first, t);
                        }
                    }
                }
                return;
            }
            case "infer": {
                if (this.inLambda > 0) {
                    throw new AIError(
                        ErrorCodes.TYPE_MISMATCH,
                        "lambda body calls infer<T>: lambdas are synchronous",
                        0, 0,
                        "a synchronous expression",
                        "infer",
                        "Move the infer call out of the lambda or use a named function"
                    );
                }
                for (const a of e.args) this.checkExpr(a.value, f);
                const promptArg = e.args.find((a) => a.name === "prompt");
                if (promptArg) {
                    const t = this.typeOf(promptArg.value);
                    if (t && t.name !== "String" && t.name !== "Unknown") {
                        throw this.mismatch("infer prompt", { name: "String", args: [], nullable: false }, t);
                    }
                }
                return;
            }
            case "member":
                this.checkExpr(e.object, f);
                return;
            case "ok":
            case "err":
            case "some":
                this.checkExpr(e.value, f);
                return;
            default:
                return;
        }
    }

    constructor(private ast: AST.Program, private file: string) {
        for (const s of ast.structs) {
            this.structMap.set(s.name, s);
        }
        for (const f of ast.functions) {
            this.userFns.add(f.name);
            this.fnDecls.set(f.name, f);
        }
    }

    transpile(): string {
        this.validateMain();
        this.computeRequiredEffects();

        this.lines.push(`// Generated by aic v${AI_VERSION} — do not edit directly.`);
        this.lines.push("// Source: " + this.file);
        this.lines.push("");
        this.lines.push("// ---- runtime shims ----");
        this.lines.push(this.runtimeShim());
        this.lines.push("");
        this.lines.push("// ---- structs ----");
        for (const s of this.ast.structs) {
            this.lines.push(this.emitStruct(s));
        }
        this.lines.push("");
        this.lines.push("// ---- functions ----");
        for (const f of this.ast.functions) {
            this.lines.push(this.emitFn(f));
            this.lines.push("");
        }
        if (this.userFns.has("main")) {
            this.lines.push(this.mainRunner());
            this.lines.push("");
        }
        return this.lines.join("\n");
    }

    /** main must be `fn main() -> Result<(), Error>`. */
    private validateMain(): void {
        const main = this.fnDecls.get("main");
        if (!main) return;
        const ret = main.returnType;
        const errorType = ret.args[1]?.name;
        const valid =
            main.params.length === 0 &&
            ret.name === "Result" &&
            ret.args[0]?.name === "Unit" &&
            (errorType === "Error" || errorType === "AIError") &&
            !ret.nullable;
        if (!valid) {
            throw new AIError(
                ErrorCodes.INVALID_MAIN,
                "main must be declared as `fn main() -> Result<(), Error>`",
                0, 0,
                "fn main() -> Result<(), Error>",
                `fn main(${main.params.map((p) => `${p.name}: ${p.type.name}`).join(", ")}) -> ${ret.name}`,
                "Change main's signature; return Ok(()) on success and Err(e) on failure"
            );
        }
    }

    private runtimeShim(): string {
        return [
            "type Result<T, E> = { ok: true; value: T } | { ok: false; error: E };",
            "const Ok = <T>(value: T) => ({ ok: true as const, value });",
            "const Err = <E>(error: E) => ({ ok: false as const, error });",
            "type Option<T> = T | null;",
            "const Some = <T>(value: T) => value;",
            "const None = null;",
            "type AIError = { code: string; message: string; detail?: unknown };",
            "const io = {",
            "    println: (...args: unknown[]) => console.log(...args),",
            "    print: (s: unknown) => process.stdout.write(String(s)),",
            "};",
            "",
            "// JSON Schema (subset) validator used by __ai_infer.",
            "function __ai_validate(value: unknown, schema: any, path: string): string[] {",
            "    const errs: string[] = [];",
            "    if (schema.oneOf) {",
            "        const ok = schema.oneOf.some((s: any) => __ai_validate(value, s, path).length === 0);",
            "        if (!ok) errs.push(path + \": does not match any allowed variant\");",
            "        return errs;",
            "    }",
            "    if (schema.type === \"null\") { if (value !== null) errs.push(path + \": expected null\"); return errs; }",
            "    if (schema.type === \"object\") {",
            "        if (typeof value !== \"object\" || value === null || Array.isArray(value)) {",
            "            errs.push(path + \": expected object\"); return errs;",
            "        }",
            "        const obj = value as Record<string, unknown>;",
            "        for (const req of schema.required || []) {",
            "            if (!(req in obj)) errs.push(path + \": missing required field '\" + req + \"'\");",
            "        }",
            "        if (schema.additionalProperties === false) {",
            "            const allowed = new Set(Object.keys(schema.properties || {}));",
            "            for (const k of Object.keys(obj)) {",
            "                if (!allowed.has(k)) errs.push(path + \": unexpected field '\" + k + \"'\");",
            "            }",
            "        }",
            "        for (const [k, s] of Object.entries(schema.properties || {})) {",
            "            if (k in obj) errs.push(...__ai_validate(obj[k], s, path + \".\" + k));",
            "        }",
            "        return errs;",
            "    }",
            "    if (schema.type === \"array\") {",
            "        if (!Array.isArray(value)) { errs.push(path + \": expected array\"); return errs; }",
            "        if (schema.items) {",
            "            (value as unknown[]).forEach((v, i) => errs.push(...__ai_validate(v, schema.items, path + \"[\" + i + \"]\")));",
            "        }",
            "        return errs;",
            "    }",
            "    if (schema.type === \"integer\") {",
            "        if (typeof value !== \"number\" || !Number.isInteger(value)) errs.push(path + \": expected integer\");",
            "        return errs;",
            "    }",
            "    if (schema.type === \"number\") { if (typeof value !== \"number\") errs.push(path + \": expected number\"); return errs; }",
            "    if (schema.type === \"boolean\") { if (typeof value !== \"boolean\") errs.push(path + \": expected boolean\"); return errs; }",
            "    if (schema.type === \"string\") { if (typeof value !== \"string\") errs.push(path + \": expected string\"); return errs; }",
            "    return errs;",
            "}",
            "",
            "// infer<T> runtime. Contract (never throws — failures are Result values):",
            "//   - calls the configured provider (AI_API_KEY, AI_URL, AI_MODEL env vars)",
            "//   - validates the response against the struct's derived JSON Schema",
            "//   - retries schema failures once, then returns Err with codes:",
            "//       AI0100 no provider configured, AI0101 schema validation failed,",
            "//       AI0102 provider request failed",
            "async function __ai_infer<T>(prompt: string, schema: object): Promise<Result<T, AIError>> {",
            "    const fail = (code: string, message: string, detail?: unknown): Result<T, AIError> =>",
            "        Err({ code, message, detail });",
            "    const key = process.env.AI_API_KEY;",
            "    if (!key) {",
            "        return fail(\"AI0100\", \"No AI provider configured: set AI_API_KEY (and optionally AI_URL, AI_MODEL)\");",
            "    }",
            "    const url = process.env.AI_URL || \"https://api.openai.com/v1/chat/completions\";",
            "    const model = process.env.AI_MODEL || \"gpt-4o-mini\";",
            "    const maxAttempts = 2;",
            "    let lastErrs: unknown = [];",
            "    for (let attempt = 0; attempt < maxAttempts; attempt++) {",
            "        let resp: Response;",
            "        try {",
            "            resp = await fetch(url, {",
            "                method: \"POST\",",
            "                headers: { \"Content-Type\": \"application/json\", Authorization: \"Bearer \" + key },",
            "                body: JSON.stringify({",
            "                    model,",
            "                    messages: [{ role: \"user\", content: prompt + \"\\n\\nRespond with ONLY a JSON object matching this schema:\\n\" + JSON.stringify(schema) }],",
            "                    response_format: { type: \"json_object\" },",
            "                }),",
            "            });",
            "        } catch (e) {",
            "            return fail(\"AI0102\", \"Provider request failed: \" + String(e));",
            "        }",
            "        if (!resp.ok) {",
            "            return fail(\"AI0102\", \"Provider request failed: HTTP \" + resp.status);",
            "        }",
            "        let data: any;",
            "        try { data = await resp.json(); } catch { lastErrs = [\"response was not valid JSON\"]; continue; }",
            "        if (data === null || typeof data !== \"object\") {",
            "            lastErrs = [\"response was not a valid provider envelope\"];",
            "            continue;",
            "        }",
            "        const content = data.choices?.[0]?.message?.content;",
            "        let parsed: unknown;",
            "        try { parsed = JSON.parse(content); } catch { lastErrs = [\"response was not valid JSON\"]; continue; }",
            "        const errs = __ai_validate(parsed, schema, \"$\");",
            "        if (errs.length === 0) return Ok(parsed as T);",
            "        lastErrs = errs;",
            "    }",
            "    return fail(\"AI0101\", \"Schema validation failed after \" + maxAttempts + \" attempts\", lastErrs);",
            "}"
        ].join("\n");
    }

    private mainRunner(): string {
        return [
            "// ---- entry point ----",
            "main().then((r) => {",
            "    if (!r.ok) {",
            "        console.error(JSON.stringify(r.error));",
            "        process.exit(1);",
            "    }",
            "}, (e: unknown) => {",
            "    console.error(e instanceof Error ? String(e) : JSON.stringify(e));",
            "    process.exit(1);",
            "});",
        ].join("\n");
    }

    private emitStruct(s: AST.StructDecl): string {
        const fields = s.fields
            .map((f) => `  ${f.name}: ${this.typeToTs(f.type)};`)
            .join("\n");
        return `export interface ${s.name} {\n${fields}\n}`;
    }

    /**
     * Required effects per function, computed to a fixpoint so that effects
     * propagate transitively through calls to user functions and through
     * if/while conditions.
     */
    private computeRequiredEffects(): void {
        for (const f of this.ast.functions) {
            this.requiredEffects.set(f.name, new Set());
        }
        let changed = true;
        while (changed) {
            changed = false;
            for (const f of this.ast.functions) {
                const set = this.requiredEffects.get(f.name)!;
                const before = set.size;
                this.collectEffectsInStmts(f.body, set);
                if (set.size > before) changed = true;
            }
        }
    }

    private collectEffectsInStmts(stmts: AST.Stmt[], set: Set<string>): void {
        for (const s of stmts) this.collectEffectsInStmt(s, set);
    }

    private collectEffectsInStmt(s: AST.Stmt, set: Set<string>): void {
        switch (s.kind) {
            case "let":
            case "var":
                this.collectEffectsInExpr(s.value, set);
                break;
            case "assign":
                if (s.target.kind === "member") this.collectEffectsInExpr(s.target, set);
                this.collectEffectsInExpr(s.value, set);
                break;
            case "return":
            case "expr":
                this.collectEffectsInExpr(s.value, set);
                break;
            case "if":
                this.collectEffectsInExpr(s.cond, set);
                this.collectEffectsInStmts(s.then, set);
                if (s.else) this.collectEffectsInStmts(s.else, set);
                break;
            case "while":
                this.collectEffectsInExpr(s.cond, set);
                this.collectEffectsInStmts(s.body, set);
                break;
            case "for":
                this.collectEffectsInExpr(s.iterable, set);
                this.collectEffectsInStmts(s.body, set);
                break;
        }
    }

    private isIoPath(path: string[]): boolean {
        const last = path[path.length - 1];
        const mod = path[path.length - 2];
        return mod === "io" && (last === "println" || last === "print");
    }

    private collectEffectsInExpr(e: AST.Expr, set: Set<string>): void {
        switch (e.kind) {
            case "infer":
                set.add("infer");
                for (const a of e.args) this.collectEffectsInExpr(a.value, set);
                return;
            case "qualified":
                if (this.isIoPath(e.path)) set.add("io");
                for (const a of e.args) this.collectEffectsInExpr(a.value, set);
                return;
            case "call": {
                const calleeReq = this.requiredEffects.get(e.callee);
                if (calleeReq) for (const eff of calleeReq) set.add(eff);
                for (const a of e.args) this.collectEffectsInExpr(a.value, set);
                return;
            }
            case "struct_literal":
                for (const f of e.fields) this.collectEffectsInExpr(f.value, set);
                return;
            case "list_literal":
                for (const el of e.elements) this.collectEffectsInExpr(el, set);
                return;
            case "member":
                this.collectEffectsInExpr(e.object, set);
                return;
            case "binary":
                this.collectEffectsInExpr(e.left, set);
                this.collectEffectsInExpr(e.right, set);
                return;
            case "unary":
                this.collectEffectsInExpr(e.operand, set);
                return;
            case "ok":
            case "err":
            case "some":
                this.collectEffectsInExpr(e.value, set);
                return;
            case "lambda":
                this.collectEffectsInStmts(e.body, set);
                return;
            default:
                return;
        }
    }

    private emitFn(f: AST.FnDecl): string {
        const required = this.requiredEffects.get(f.name)!;

        if (required.has("infer") && !f.effects.includes("infer")) {
            throw new AIError(
                ErrorCodes.INFER_MISSING_EFFECT,
                `Function '${f.name}' calls infer (directly or transitively) but does not declare effect(infer)`,
                0, 0,
                "effect(infer) in signature",
                f.effects.join(", ") || "(none)",
                "Add effect(infer) to the function signature"
            );
        }
        if (required.has("io") && !f.effects.includes("io")) {
            throw new AIError(
                ErrorCodes.IO_MISSING_EFFECT,
                `Function '${f.name}' performs io (directly or transitively) but does not declare effect(io)`,
                0, 0,
                "effect(io) in signature",
                f.effects.join(", ") || "(none)",
                "Add effect(io) to the function signature"
            );
        }

        // Static type checks (A3): Int/Float split, no implicit conversions.
        // Runs after effect validation so effect errors keep precedence.
        this.checkFn(f);

        const params = f.params
            .map((p) => `${p.name}: ${this.typeToTs(p.type)}`)
            .join(", ");
        const ret = this.typeToTs(f.returnType);

        this.pushScope();
        for (const p of f.params) this.declare(p.name, p.type);
        const bodyLines = this.emitStmts(f.body, 1);
        this.popScope();
        return [
            `export async function ${f.name}(${params}): Promise<${ret}> {`,
            bodyLines,
            `}`
        ].join("\n");
    }

    private emitStmts(stmts: AST.Stmt[], depth: number): string {
        const indent = "  ".repeat(depth);
        return stmts
            .map((s) => {
                switch (s.kind) {
                    case "let": {
                        const line = `${indent}const ${s.name}: ${this.typeToTs(s.type)} = ${this.emitExpr(s.value)};`;
                        this.declare(s.name, s.type);
                        return line;
                    }
                    case "var": {
                        const line = `${indent}let ${s.name}: ${this.typeToTs(s.type)} = ${this.emitExpr(s.value)};`;
                        this.declare(s.name, s.type);
                        return line;
                    }
                    case "assign": {
                        const target = this.emitExpr(s.target);
                        return `${indent}${target} = ${this.emitExpr(s.value)};`;
                    }
                    case "return":
                        return `${indent}return ${this.emitExpr(s.value)};`;
                    case "expr":
                        return `${indent}${this.emitExpr(s.value)};`;
                    case "if": {
                        const head = `${indent}if (${this.emitExpr(s.cond)}) {`;
                        this.pushScope();
                        const thenBody = this.emitStmts(s.then, depth + 1);
                        this.popScope();
                        const lines = [head, thenBody, `${indent}}`];
                        if (s.else) {
                            lines[lines.length - 1] = `${indent}} else {`;
                            this.pushScope();
                            lines.push(this.emitStmts(s.else, depth + 1));
                            this.popScope();
                            lines.push(`${indent}}`);
                        }
                        return lines.join("\n");
                    }
                    case "while": {
                        const head = `${indent}while (${this.emitExpr(s.cond)}) {`;
                        this.pushScope();
                        const body = this.emitStmts(s.body, depth + 1);
                        this.popScope();
                        return [head, body, `${indent}}`].join("\n");
                    }
                    case "for": {
                        // The iterable must be a List<T>; the loop variable
                        // is bound (const, like let) to T for the body only.
                        // An unknowable iterable type is left to tsc.
                        const iterType = this.typeOf(s.iterable);
                        let elem: AST.TypeExpr | undefined;
                        if (iterType !== undefined) {
                            if (iterType.name !== "List" || !iterType.args[0]) {
                                throw new AIError(
                                    ErrorCodes.FOR_NOT_ITERABLE,
                                    `for/in can only iterate over a List, got '${this.describeType(iterType)}'`,
                                    0, 0,
                                    "List<T>",
                                    this.describeType(iterType),
                                    "Iterate over a List value (a List parameter, field, or call result)"
                                );
                            }
                            elem = iterType.args[0];
                        }
                        const head = `${indent}for (const ${s.variable} of ${this.emitExpr(s.iterable)}) {`;
                        // NOTE: no type annotation on the loop variable —
                        // TS forbids annotations on for-of bindings, and it
                        // infers the element type from the iterable anyway.
                        // The ai-side binding (elem) is still recorded in
                        // the scope so the body type-checks against it.
                        this.pushScope();
                        if (elem) this.declare(s.variable, elem);
                        const body = this.emitStmts(s.body, depth + 1);
                        this.popScope();
                        return [head, body, `${indent}}`].join("\n");
                    }
                }
            })
            .join("\n");
    }

    private emitQualified(path: string[], args: string): string {
        if (this.isIoPath(path)) {
            if (path[path.length - 1] === "println") return `console.log(${args})`;
            return `process.stdout.write(String(${args}))`;
        }
        throw new AIError(
            ErrorCodes.UNKNOWN_STDLIB_FUNCTION,
            `Unknown standard-library function '${path.join("::")}'`,
            0, 0,
            "io::println or io::print",
            path.join("::"),
            "v0.1 ships only io::println and io::print"
        );
    }

    private emitExpr(e: AST.Expr): string {
        switch (e.kind) {
            case "number":
                return e.value;
            case "string":
                return JSON.stringify(e.value);
            case "bool":
                return e.value ? "true" : "false";
            case "null":
                return "null";
            case "unit":
                return "undefined";
            case "ident":
                return e.name;
            case "member":
                return `${this.emitExpr(e.object)}.${e.name}`;
            case "call": {
                const args = e.args.map((a) => this.emitExpr(a.value)).join(", ");
                if (this.userFns.has(e.callee)) {
                    // Parenthesized so member access binds to the resolved value:
                    // `(await make()).x`, not `await make().x`.
                    return `(await ${e.callee}(${args}))`;
                }
                return `${e.callee}(${args})`;
            }
            case "qualified": {
                const args = e.args.map((a) => this.emitExpr(a.value)).join(", ");
                return this.emitQualified(e.path, args);
            }
            case "struct_literal": {
                const struct = this.structMap.get(e.name);
                if (!struct) {
                    throw new AIError(
                        ErrorCodes.LITERAL_TARGET_NOT_STRUCT,
                        `Struct literal '${e.name} { ... }' names a type that is not a declared struct`,
                        0, 0,
                        "declared struct name",
                        e.name,
                        "Declare the struct in the same module or use a struct type"
                    );
                }
                const known = new Set(struct.fields.map((f) => f.name));
                for (const f of e.fields) {
                    if (f.name && !known.has(f.name)) {
                        throw new AIError(
                            ErrorCodes.LITERAL_TARGET_NOT_STRUCT,
                            `Struct '${e.name}' has no field '${f.name}'`,
                            0, 0,
                            `one of: ${[...known].join(", ")}`,
                            f.name,
                            "Remove the field or add it to the struct definition"
                        );
                    }
                }
                const fields = e.fields
                    .map((f) => `${f.name}: ${this.emitExpr(f.value)}`)
                    .join(", ");
                return `{ ${fields} }`;
            }
            case "list_literal":
                return `[${e.elements.map((el) => this.emitExpr(el)).join(", ")}]`;
            case "infer": {
                const struct = this.structMap.get(e.typeName);
                if (!struct) {
                    throw new AIError(
                        ErrorCodes.INFER_TARGET_NOT_STRUCT,
                        `infer<${e.typeName}> target is not a declared struct`,
                        0, 0,
                        "declared struct name",
                        e.typeName,
                        "Declare the struct in the same module or use a struct type"
                    );
                }
                const schema = JSON.stringify(deriveJsonSchema(struct, this.structMap));
                const promptArg = e.args.find((a) => a.name === "prompt");
                const promptExpr = promptArg
                    ? this.emitExpr(promptArg.value)
                    : '""';
                return `(await __ai_infer<${e.typeName}>(${promptExpr}, ${schema}))`;
            }
            case "binary": {
                // Keyword operators are lowered to their TS equivalents.
                const op = e.op === "and" ? "&&" : e.op === "or" ? "||" : e.op;
                // Int / Int is integer division (truncates toward zero);
                // JS `/` would produce a float, so wrap it. Float / Float
                // and unknown-typed division keep the plain operator.
                if (e.op === "/") {
                    const lt = this.typeOf(e.left);
                    const rt = this.typeOf(e.right);
                    if (lt?.name === "Int" && rt?.name === "Int") {
                        return `Math.trunc(${this.emitExpr(e.left)} / ${this.emitExpr(e.right)})`;
                    }
                }
                return `(${this.emitExpr(e.left)} ${op} ${this.emitExpr(e.right)})`;
            }
            case "unary":
                return `(${e.op === "not" ? "!" : e.op}${this.emitExpr(e.operand)})`;
            case "ok":
                return `Ok(${this.emitExpr(e.value)})`;
            case "err":
                return `Err(${this.emitExpr(e.value)})`;
            case "some":
                return `Some(${this.emitExpr(e.value)})`;
            case "none":
                return "None";
            case "lambda": {
                const params = e.params
                    .map((pp) => `${pp.name}: ${this.typeToTs(pp.type ?? { name: "Unknown", args: [], nullable: false })}`)
                    .join(", ");
                const ret = e.returnType ? this.typeToTs(e.returnType) : "unknown";
                this.pushScope();
                for (const pp of e.params) {
                    if (pp.type) this.declare(pp.name, pp.type);
                }
                let out: string;
                const only = e.body[0];
                if (e.body.length === 1 && only.kind === "return") {
                    out = `(${params}): ${ret} => ${this.emitExpr(only.value)}`;
                } else {
                    out = `(${params}): ${ret} => {\n${this.emitStmts(e.body, 1)}\n}`;
                }
                this.popScope();
                return out;
            }
        }
    }

    private typeToTs(t: AST.TypeExpr): string {
        if (t.name === "Unit") return "void";
        let base: string;
        switch (t.name) {
            case "Int":
            case "Float":
                base = "number";
                break;
            case "Bool":
                base = "boolean";
                break;
            case "String":
                base = "string";
                break;
            case "List":
                base = `${this.typeToTs(t.args[0])}[]`;
                break;
            case "Option":
                base = `${this.typeToTs(t.args[0])} | null`;
                break;
            case "Result":
                base = `Result<${this.typeToTs(t.args[0])}, ${this.typeToTs(t.args[1])}>`;
                break;
            case "Fn": {
                // Fn<P1, ..., Pn, R>: the last argument is the return type;
                // Fn<R> alone is a zero-parameter function returning R.
                if (t.args.length === 0) {
                    base = "() => unknown";
                    break;
                }
                const ret = t.args[t.args.length - 1];
                const params = t.args.slice(0, -1);
                base = `(${params.map((pp, i) => `p${i}: ${this.typeToTs(pp)}`).join(", ")}) => ${this.typeToTs(ret)}`;
                break;
            }
            case "Unknown":
                base = "unknown";
                break;
            default:
                base = t.name;
        }
        if (t.nullable) {
            base = `${base} | null`;
        }
        return base;
    }
}
