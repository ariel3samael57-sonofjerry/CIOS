import { AIError, ErrorCodes } from "./errors";

export type TokenType =
    | "IDENT" | "NUMBER" | "STRING"
    | "FN" | "STRUCT" | "LET" | "VAR" | "RETURN"
    | "IF" | "ELSE" | "WHILE" | "FOR" | "IN"
    | "TRUE" | "FALSE" | "NULL"
    | "OK" | "ERR" | "SOME" | "NONE"
    | "INFER" | "EFFECT" | "IMPORT" | "AS" | "PUB"
    | "AND" | "OR" | "NOT"
    | "EQ" | "NEQ" | "ASSIGN"
    | "PLUS" | "MINUS" | "STAR" | "SLASH" | "CARET"
    | "LT" | "GT" | "ARROW" | "QUESTION"
    | "LPAREN" | "RPAREN" | "LBRACE" | "RBRACE"
    | "LBRACKET" | "RBRACKET"
    | "COMMA" | "SEMICOLON" | "COLON" | "DCOLON" | "DOT"
    | "EOF";

export interface Token {
    type: TokenType;
    value: string;
    line: number;
    column: number;
}

const KEYWORDS: Record<string, TokenType> = {
    fn: "FN", struct: "STRUCT", let: "LET", var: "VAR", return: "RETURN",
    if: "IF", else: "ELSE", while: "WHILE", for: "FOR", in: "IN",
    true: "TRUE", false: "FALSE", null: "NULL",
    Ok: "OK", Err: "ERR", Some: "SOME", None: "NONE",
    infer: "INFER", effect: "EFFECT", import: "IMPORT", as: "AS", pub: "PUB",
    and: "AND", or: "OR", not: "NOT"
};

export class Lexer {
    private pos = 0;
    private line = 1;
    private col = 1;

    constructor(private src: string, private file: string) {}

    private peek(): string {
        return this.src[this.pos] || "";
    }

    private advance(): string {
        const c = this.src[this.pos++];
        if (c === "\n") {
            this.line++;
            this.col = 1;
        } else {
            this.col++;
        }
        return c;
    }

    tokenize(): Token[] {
        const tokens: Token[] = [];
        while (this.pos < this.src.length) {
            const c = this.peek();
            if (c === " " || c === "\t" || c === "\n" || c === "\r") {
                this.advance();
                continue;
            }
            if (c === "/" && this.src[this.pos + 1] === "/") {
                while (this.pos < this.src.length && this.peek() !== "\n") this.advance();
                continue;
            }
            if (c === '"') {
                tokens.push(this.readString());
                continue;
            }
            if (/[0-9]/.test(c)) {
                tokens.push(this.readNumber());
                continue;
            }
            if (/[a-zA-Z_]/.test(c)) {
                tokens.push(this.readIdent());
                continue;
            }
            tokens.push(this.readSymbol());
        }
        tokens.push({ type: "EOF", value: "", line: this.line, column: this.col });
        return tokens;
    }

    private readString(): Token {
        const line = this.line;
        const col = this.col;
        this.advance();
        let val = "";
        while (this.pos < this.src.length && this.peek() !== '"') {
            val += this.advance();
        }
        if (this.peek() !== '"') {
            throw new AIError(
                ErrorCodes.UNTERMINATED_STRING,
                "Unterminated string literal",
                line, col,
                'closing "',
                "EOF",
                "Add a closing double-quote"
            );
        }
        this.advance();
        return { type: "STRING", value: val, line, column: col };
    }

    private readNumber(): Token {
        const line = this.line;
        const col = this.col;
        let val = "";
        while (/[0-9.]/.test(this.peek())) val += this.advance();
        if ((val.match(/\./g) || []).length > 1) {
            throw new AIError(
                ErrorCodes.INVALID_NUMBER,
                "Invalid number literal",
                line, col,
                "single decimal point",
                val,
                "Remove extra decimal point"
            );
        }
        return { type: "NUMBER", value: val, line, column: col };
    }

    private readIdent(): Token {
        const line = this.line;
        const col = this.col;
        let val = "";
        while (/[a-zA-Z0-9_]/.test(this.peek())) val += this.advance();
        const kw = KEYWORDS[val];
        return { type: kw || "IDENT", value: val, line, column: col };
    }

    private readSymbol(): Token {
        const line = this.line;
        const col = this.col;
        const two = this.src.slice(this.pos, this.pos + 2);
        if (two === "->") { this.pos += 2; this.col += 2; return { type: "ARROW", value: "->", line, column: col }; }
        if (two === "::") { this.pos += 2; this.col += 2; return { type: "DCOLON", value: "::", line, column: col }; }
        if (two === "==") { this.pos += 2; this.col += 2; return { type: "EQ", value: "==", line, column: col }; }
        if (two === "!=") { this.pos += 2; this.col += 2; return { type: "NEQ", value: "!=", line, column: col }; }
        if (two === "&&" || two === "||") {
            throw new AIError(
                ErrorCodes.SYMBOLIC_LOGICAL,
                "Symbolic logical operator is forbidden in ai",
                line, col,
                "keyword 'and' / 'or'",
                two,
                "Replace && with 'and', || with 'or'"
            );
        }
        const c = this.advance();
        const map: Record<string, TokenType> = {
            "=": "ASSIGN", "+": "PLUS", "-": "MINUS", "*": "STAR", "/": "SLASH", "^": "CARET",
            "<": "LT", ">": "GT", "?": "QUESTION",
            "(": "LPAREN", ")": "RPAREN", "{": "LBRACE", "}": "RBRACE",
            "[": "LBRACKET", "]": "RBRACKET",
            ",": "COMMA", ";": "SEMICOLON", ":": "COLON", ".": "DOT"
        };
        const t = map[c];
        if (!t) {
            throw new AIError(
                ErrorCodes.UNEXPECTED_TOKEN,
                `Unexpected character '${c}'`,
                line, col,
                "valid token",
                c,
                ""
            );
        }
        return { type: t, value: c, line, column: col };
    }
}
