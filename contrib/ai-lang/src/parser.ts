import { Token } from "./lexer";
import { AIError, ErrorCodes } from "./errors";
import * as AST from "./ast";

export class Parser {
    private pos = 0;

    constructor(private tokens: Token[], private file: string) {}

    private peek(): Token { return this.tokens[this.pos]; }
    private peek2(): Token | undefined { return this.tokens[this.pos + 1]; }
    private next(): Token { return this.tokens[this.pos++]; }

    private expect(type: string, hint: string): Token {
        const t = this.peek();
        if (t.type !== type) {
            throw new AIError(
                ErrorCodes.UNEXPECTED_TOKEN,
                `Expected ${type}`,
                t.line, t.column,
                type, t.type,
                hint
            );
        }
        return this.next();
    }

    parseProgram(): AST.Program {
        const prog: AST.Program = { imports: [], structs: [], functions: [] };
        while (this.peek().type !== "EOF") {
            const t = this.peek();
            if (t.type === "IMPORT") prog.imports.push(this.parseImport());
            else if (t.type === "STRUCT") prog.structs.push(this.parseStruct());
            else if (t.type === "FN") prog.functions.push(this.parseFn());
            else {
                throw new AIError(
                    ErrorCodes.UNEXPECTED_TOKEN,
                    `Expected import, struct, or fn`,
                    t.line, t.column,
                    "top-level declaration",
                    t.value,
                    "Start with 'import', 'struct', or 'fn'"
                );
            }
        }
        return prog;
    }

    private parseImport(): AST.ImportDecl {
        this.next();
        const path: string[] = [this.expect("IDENT", "module name").value];
        while (this.peek().type === "DCOLON") {
            this.next();
            path.push(this.expect("IDENT", "module segment").value);
        }
        this.expect("SEMICOLON", "terminate import with ;");
        return { path };
    }

    private parseStruct(): AST.StructDecl {
        this.next();
        const name = this.expect("IDENT", "struct name").value;
        this.expect("LBRACE", "open struct body");
        const fields: AST.FieldDecl[] = [];
        while (this.peek().type !== "RBRACE") {
            const fn = this.expect("IDENT", "field name").value;
            this.expect("COLON", "field type separator");
            const ft = this.parseType();
            this.expect("COMMA", "terminate field with ,");
            fields.push({ name: fn, type: ft });
        }
        this.expect("RBRACE", "close struct body");
        return { name, fields };
    }

    private parseFn(): AST.FnDecl {
        this.next();
        const name = this.expect("IDENT", "function name").value;
        this.expect("LPAREN", "open parameter list");
        const params: AST.ParamDecl[] = [];
        while (this.peek().type !== "RPAREN") {
            const pn = this.expect("IDENT", "parameter name").value;
            this.expect("COLON", "parameter type separator");
            const pt = this.parseType();
            params.push({ name: pn, type: pt });
            if (this.peek().type === "COMMA") this.next();
        }
        this.expect("RPAREN", "close parameter list");
        this.expect("ARROW", "return type arrow");
        const ret = this.parseType();
        const effects: string[] = [];
        if (this.peek().type === "EFFECT") {
            this.next();
            this.expect("LPAREN", "open effect list");
            while (this.peek().type !== "RPAREN") {
                // Effect names may be reserved keywords (e.g. `infer`)
                const t = this.peek();
                if (t.type === "IDENT" || t.type === "INFER") {
                    effects.push(t.value);
                    this.next();
                } else {
                    throw new AIError(
                        ErrorCodes.UNKNOWN_EFFECT,
                        "Expected effect name",
                        t.line, t.column,
                        "effect name (io, infer, net, ...)",
                        t.value,
                        "Declare effects like effect(io, infer)"
                    );
                }
                if (this.peek().type === "COMMA") this.next();
            }
            this.expect("RPAREN", "close effect list");
        }
        const body = this.parseBlock();
        return { name, params, returnType: ret, effects, body };
    }

    private parseType(): AST.TypeExpr {
        // Unit type: ()
        if (this.peek().type === "LPAREN" && this.peek2()?.type === "RPAREN") {
            this.next();
            this.next();
            return { name: "Unit", args: [], nullable: false };
        }
        const t = this.peek();
        if (t.type !== "IDENT") {
            throw new AIError(
                ErrorCodes.EXPECTED_TYPE,
                "Expected a type name",
                t.line, t.column,
                "type identifier",
                t.value,
                "Use Int, String, Bool, Float, (), List, Result, or a struct name"
            );
        }
        this.next();
        let dim: AST.Dim | undefined;
        if (this.peek().type === "LBRACKET") {
            if (t.value !== "Int" && t.value !== "Float") {
                const b = this.peek();
                throw new AIError(
                    ErrorCodes.INVALID_DIMENSION,
                    `Dimension annotation on non-numeric type '${t.value}'`,
                    b.line, b.column,
                    "Int[...] or Float[...]",
                    `${t.value}[...]`,
                    "Only Int and Float carry dimensions, e.g. Float[m/s]"
                );
            }
            dim = this.parseDim();
        }
        const args: AST.TypeExpr[] = [];
        if (this.peek().type === "LT") {
            this.next();
            while (this.peek().type !== "GT") {
                args.push(this.parseType());
                if (this.peek().type === "COMMA") this.next();
            }
            this.expect("GT", "close generic arguments");
        }
        const nullable = this.peek().type === "QUESTION";
        if (nullable) this.next();
        const type: AST.TypeExpr = { name: t.value, args, nullable };
        if (dim && Object.keys(dim).length > 0) type.dim = dim;
        return type;
    }

    /**
     * Dimension annotation after Int/Float: `[` unit { (`*` | `/`) unit } `]`
     * where unit is `name`, `name^n` (n an integer, may be negative) or `1`.
     * Operators associate left to right, so `m/s*s` is m. Exponents of the
     * same unit add up and zero exponents vanish, so `m/m` is dimensionless.
     */
    private parseDim(): AST.Dim {
        this.expect("LBRACKET", "open dimension");
        const dim: AST.Dim = {};
        let sign = 1;
        for (;;) {
            const tok = this.peek();
            if (tok.type === "NUMBER") {
                if (tok.value !== "1") this.badDim(tok, "the number 1 or a unit name");
                this.next();
            } else if (tok.type === "IDENT") {
                this.next();
                let exp = 1;
                if (this.peek().type === "CARET") {
                    this.next();
                    let neg = false;
                    if (this.peek().type === "MINUS") {
                        this.next();
                        neg = true;
                    }
                    const n = this.peek();
                    if (n.type !== "NUMBER" || !/^[0-9]+$/.test(n.value)) this.badDim(n, "an integer exponent");
                    this.next();
                    exp = (neg ? -1 : 1) * parseInt(n.value, 10);
                }
                dim[tok.value] = (dim[tok.value] ?? 0) + sign * exp;
            } else {
                this.badDim(tok, "a unit name");
            }
            const op = this.peek();
            if (op.type === "STAR") {
                this.next();
                sign = 1;
            } else if (op.type === "SLASH") {
                this.next();
                sign = -1;
            } else {
                break;
            }
        }
        this.expect("RBRACKET", "close dimension");
        for (const k of Object.keys(dim)) if (dim[k] === 0) delete dim[k];
        return dim;
    }

    private badDim(tok: Token, expected: string): never {
        throw new AIError(
            ErrorCodes.INVALID_DIMENSION,
            "Malformed dimension annotation",
            tok.line, tok.column,
            expected,
            tok.value === "" ? "end of input" : tok.value,
            "Write units like Float[m], Float[m/s^2] or Float[kg*m/s^2]"
        );
    }

    private parseBlock(): AST.Stmt[] {
        this.expect("LBRACE", "open block");
        const stmts: AST.Stmt[] = [];
        while (this.peek().type !== "RBRACE") {
            stmts.push(this.parseStmt());
        }
        this.expect("RBRACE", "close block");
        return stmts;
    }

    private parseStmt(): AST.Stmt {
        const t = this.peek();
        if (t.type === "LET" || t.type === "VAR") {
            const isLet = t.type === "LET";
            this.next();
            const name = this.expect("IDENT", "variable name").value;
            this.expect("COLON", "explicit type annotation required");
            const ty = this.parseType();
            this.expect("ASSIGN", "initializer required in v0.1");
            const value = this.parseExpr();
            this.expect("SEMICOLON", "terminate statement with ;");
            return { kind: isLet ? "let" : "var", name, type: ty, value };
        }
        if (t.type === "RETURN") {
            this.next();
            const value = this.parseExpr();
            this.expect("SEMICOLON", "terminate return with ;");
            return { kind: "return", value };
        }
        if (t.type === "IF") {
            this.next();
            this.expect("LPAREN", "open condition");
            const cond = this.parseExpr();
            this.expect("RPAREN", "close condition");
            const then = this.parseBlock();
            let els: AST.Stmt[] | undefined;
            if (this.peek().type === "ELSE") {
                this.next();
                els = this.parseBlock();
            }
            return { kind: "if", cond, then, else: els };
        }
        if (t.type === "WHILE") {
            this.next();
            this.expect("LPAREN", "open condition");
            const cond = this.parseExpr();
            this.expect("RPAREN", "close condition");
            const body = this.parseBlock();
            return { kind: "while", cond, body };
        }
        if (t.type === "FOR") {
            this.next();
            this.expect("LPAREN", "open for header");
            const variable = this.expect("IDENT", "loop variable name").value;
            this.expect("IN", "'in' separates the loop variable from the iterable");
            const iterable = this.parseExpr();
            this.expect("RPAREN", "close for header");
            const body = this.parseBlock();
            return { kind: "for", variable, iterable, body };
        }
        // Expression statement, or assignment statement (x = expr; / p.x = expr;)
        const target = this.parseExpr();
        if (this.peek().type === "ASSIGN") {
            if (target.kind !== "ident" && target.kind !== "member") {
                const at = this.peek();
                throw new AIError(
                    ErrorCodes.INVALID_ASSIGNMENT_TARGET,
                    "Invalid assignment target: only variables and struct fields can be assigned",
                    at.line, at.column,
                    "variable or field reference",
                    "expression",
                    "Assign to a name declared with var, e.g. `x = 2;`"
                );
            }
            this.next();
            const value = this.parseExpr();
            this.expect("SEMICOLON", "terminate assignment with ;");
            return { kind: "assign", target, value };
        }
        this.expect("SEMICOLON", "terminate expression statement with ;");
        return { kind: "expr", value: target };
    }

    private parseExpr(): AST.Expr {
        return this.parseOr();
    }

    private parseOr(): AST.Expr {
        let left = this.parseAnd();
        while (this.peek().type === "OR") {
            this.next();
            const right = this.parseAnd();
            left = { kind: "binary", op: "or", left, right };
        }
        return left;
    }

    private parseAnd(): AST.Expr {
        let left = this.parseNot();
        while (this.peek().type === "AND") {
            this.next();
            const right = this.parseNot();
            left = { kind: "binary", op: "and", left, right };
        }
        return left;
    }

    private parseNot(): AST.Expr {
        if (this.peek().type === "NOT") {
            this.next();
            return { kind: "unary", op: "not", operand: this.parseCompare() };
        }
        return this.parseCompare();
    }

    private parseCompare(): AST.Expr {
        let left = this.parseAdd();
        while (this.peek().type === "EQ" || this.peek().type === "NEQ") {
            const op = this.next().value;
            const right = this.parseAdd();
            left = { kind: "binary", op, left, right };
        }
        return left;
    }

    private parseAdd(): AST.Expr {
        let left = this.parseMul();
        while (this.peek().type === "PLUS" || this.peek().type === "MINUS") {
            const op = this.next().value;
            const right = this.parseMul();
            left = { kind: "binary", op, left, right };
        }
        return left;
    }

    private parseMul(): AST.Expr {
        let left = this.parseUnary();
        while (this.peek().type === "STAR" || this.peek().type === "SLASH") {
            const op = this.next().value;
            const right = this.parseUnary();
            left = { kind: "binary", op, left, right };
        }
        return left;
    }

    private parseUnary(): AST.Expr {
        if (this.peek().type === "MINUS") {
            this.next();
            return { kind: "unary", op: "-", operand: this.parsePrimary() };
        }
        return this.parsePrimary();
    }

    // Postfix: member access chains (g.message, p.x.y)
    private parsePostfix(e: AST.Expr): AST.Expr {
        let expr = e;
        while (this.peek().type === "DOT") {
            this.next();
            const name = this.expect("IDENT", "field name after .").value;
            expr = { kind: "member", object: expr, name };
        }
        return expr;
    }

    private parsePrimary(): AST.Expr {
        const t = this.peek();

        if (t.type === "NUMBER") { this.next(); return this.parsePostfix({ kind: "number", value: t.value }); }
        if (t.type === "STRING") { this.next(); return this.parsePostfix({ kind: "string", value: t.value }); }
        if (t.type === "TRUE") { this.next(); return this.parsePostfix({ kind: "bool", value: true }); }
        if (t.type === "FALSE") { this.next(); return this.parsePostfix({ kind: "bool", value: false }); }
        if (t.type === "NULL") { this.next(); return this.parsePostfix({ kind: "null" }); }
        if (t.type === "NONE") { this.next(); return this.parsePostfix({ kind: "none" }); }

        // Unit expression: ()
        if (t.type === "LPAREN" && this.peek2()?.type === "RPAREN") {
            this.next();
            this.next();
            return this.parsePostfix({ kind: "unit" });
        }

        if (t.type === "OK") {
            this.next();
            this.expect("LPAREN", "(");
            const v = this.parseExpr();
            this.expect("RPAREN", ")");
            return this.parsePostfix({ kind: "ok", value: v });
        }
        if (t.type === "ERR") {
            this.next();
            this.expect("LPAREN", "(");
            const v = this.parseExpr();
            this.expect("RPAREN", ")");
            return this.parsePostfix({ kind: "err", value: v });
        }
        if (t.type === "SOME") {
            this.next();
            this.expect("LPAREN", "(");
            const v = this.parseExpr();
            this.expect("RPAREN", ")");
            return this.parsePostfix({ kind: "some", value: v });
        }

        if (t.type === "INFER") {
            this.next();
            this.expect("LT", "open infer type");
            const typeName = this.expect("IDENT", "struct name").value;
            this.expect("GT", "close infer type");
            this.expect("LPAREN", "open infer arguments");
            const args = this.parseArgs();
            this.expect("RPAREN", "close infer arguments");
            return this.parsePostfix({ kind: "infer", typeName, args });
        }

        if (t.type === "IDENT") {
            this.next();

            // Qualified call: io::println(...) / std::io::println(...)
            if (this.peek().type === "DCOLON") {
                const path: string[] = [t.value];
                while (this.peek().type === "DCOLON") {
                    this.next();
                    path.push(this.expect("IDENT", "module segment after ::").value);
                }
                this.expect("LPAREN", "call a qualified function, e.g. io::println(...)");
                const args = this.parseArgs();
                this.expect("RPAREN", "close call arguments");
                return this.parsePostfix({ kind: "qualified", path, args });
            }

            // Function call: foo(...)
            if (this.peek().type === "LPAREN") {
                this.next();
                const args = this.parseArgs();
                this.expect("RPAREN", "close call arguments");
                return this.parsePostfix({ kind: "call", callee: t.value, args });
            }

            // Struct literal: Point { x: 1, y: 2 }
            if (this.peek().type === "LBRACE") {
                this.next();
                const fields: AST.Arg[] = [];
                while (this.peek().type !== "RBRACE") {
                    const fname = this.expect("IDENT", "struct field name").value;
                    this.expect("COLON", "field value separator");
                    fields.push({ name: fname, value: this.parseExpr() });
                    if (this.peek().type === "COMMA") this.next();
                }
                this.expect("RBRACE", "close struct literal");
                return this.parsePostfix({ kind: "struct_literal", name: t.value, fields });
            }

            return this.parsePostfix({ kind: "ident", name: t.value });
        }

        // Grouping: ( expr )
        if (t.type === "LPAREN") {
            this.next();
            const e = this.parseExpr();
            this.expect("RPAREN", ")");
            return this.parsePostfix(e);
        }

        // List literal: [1, 2, 3] (also [] — element type from context)
        if (t.type === "LBRACKET") {
            this.next();
            const elements: AST.Expr[] = [];
            while (this.peek().type !== "RBRACKET") {
                elements.push(this.parseExpr());
                if (this.peek().type === "COMMA") this.next();
            }
            this.expect("RBRACKET", "]");
            return this.parsePostfix({ kind: "list_literal", elements });
        }

        throw new AIError(
            ErrorCodes.UNEXPECTED_TOKEN,
            `Unexpected token in expression: ${t.value}`,
            t.line, t.column,
            "expression",
            t.value,
            ""
        );
    }

    private parseArgs(): AST.Arg[] {
        const args: AST.Arg[] = [];
        while (this.peek().type !== "RPAREN") {
            let name: string | undefined;
            if (this.peek().type === "IDENT" && this.tokens[this.pos + 1]?.type === "COLON") {
                name = this.next().value;
                this.next();
            }
            args.push({ name, value: this.parseExpr() });
            if (this.peek().type === "COMMA") this.next();
        }
        return args;
    }
}
