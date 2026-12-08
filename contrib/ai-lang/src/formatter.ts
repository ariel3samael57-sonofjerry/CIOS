import { Lexer, Token, TokenType } from "./lexer";
import * as fs from "fs";

/**
 * Canonical formatter for AI lang (.ai) source files.
 *
 * Token-based: the source is lexed with the real AI lang lexer (so strings
 * and `//` comments are handled exactly as the compiler sees them), then the
 * tokens are re-emitted with canonical spacing and indentation.
 *
 * Rules:
 * - 4-space indent, matching the examples in examples/.
 * - One statement per line; `{` opens a block on the same line, `}` closes
 *   on its own line. `} else {` / `} else if (...) {` stay together.
 * - Binary operators, `->`, `=`, `:` and `,` are spaced; no space before
 *   `,` `;` `)` `]` `.` `::` `?` `:`, none after `(` `[` `.` `::`.
 * - `<` / `>` are always generic brackets in ai (the grammar has no
 *   less-than / greater-than expressions), so they take no spaces.
 * - Blank lines collapse to at most one, and never directly after `{` or
 *   before `}`.
 * - `//` comments are preserved: a trailing comment stays on its line, a
 *   standalone comment keeps its place.
 * - Multi-line calls and struct literals keep their line breaks (a newline
 *   in the original source inside parens, brackets, or braces is kept).
 * - Exactly one trailing newline; no trailing whitespace.
 *
 * Formatting invalid code throws the lexer's AIError (for example an
 * unterminated string); the formatter never silently mangles input.
 */

const INDENT = "    ";

/** Tokens that never take a space before them. */
const NO_SPACE_BEFORE: ReadonlySet<TokenType> = new Set([
    "COMMA",
    "SEMICOLON",
    "RPAREN",
    "RBRACKET",
    "DOT",
    "DCOLON",
    "QUESTION",
    "COLON",
    // `<` / `>` are always generic brackets in ai: the grammar has no
    // less-than / greater-than expressions, so they take no spaces.
    "LT",
    "GT",
]);

/** Tokens that never take a space after them. */
const NO_SPACE_AFTER: ReadonlySet<TokenType> = new Set([
    "LPAREN",
    "LBRACKET",
    "DOT",
    "DCOLON",
    "LT",
    // NOTE: no "GT" here. A generic close takes no space *before* it, but
    // normal spacing *after* it (`Result<T> effect(...)`, `Result<T> = ...`);
    // the call case (`infer<T>(...)`) is handled by CALL_OPEN_PREV.
]);

/** Tokens after which `(` / `[` open a call or index (no space). */
const CALL_OPEN_PREV: ReadonlySet<TokenType> = new Set([
    "IDENT",
    "GT",
    "RBRACKET",
    "RPAREN",
    "OK",
    "ERR",
    "SOME",
    "NONE",
    "INFER",
    "EFFECT",
]);

/** Tokens that end a value, so a following `-` is binary, not unary. */
const VALUE_END: ReadonlySet<TokenType> = new Set([
    "IDENT",
    "NUMBER",
    "STRING",
    "TRUE",
    "FALSE",
    "NULL",
    "RPAREN",
    "RBRACKET",
]);

function needsSpace(prev: Token | null, cur: Token, prevUnaryMinus: boolean): boolean {
    if (prev === null) return false;
    if (prevUnaryMinus) return false;
    if (NO_SPACE_BEFORE.has(cur.type)) return false;
    if (NO_SPACE_AFTER.has(prev.type)) return false;
    if (cur.type === "LPAREN" || cur.type === "LBRACKET") {
        return !CALL_OPEN_PREV.has(prev.type);
    }
    return true;
}

/** Collect `//` comments by original line number (string-aware). */
function collectComments(source: string): Map<number, string> {
    const out = new Map<number, string>();
    let line = 1;
    let inString = false;
    for (let i = 0; i < source.length; i++) {
        const c = source[i];
        if (c === "\n") {
            line++;
            continue;
        }
        if (inString) {
            if (c === '"') inString = false;
            continue;
        }
        if (c === '"') {
            inString = true;
            continue;
        }
        if (c === "/" && source[i + 1] === "/") {
            let end = source.indexOf("\n", i);
            if (end === -1) end = source.length;
            if (!out.has(line)) out.set(line, source.slice(i, end).trimEnd());
            i = end - 1;
        }
    }
    return out;
}

export function formatAI(source: string, file = "<input>"): string {
    const tokens = new Lexer(source, file)
        .tokenize()
        .filter((t) => t.type !== "EOF");
    const comments = collectComments(source);
    const lines: string[] = [];

    if (tokens.length === 0) {
        // Comment-only (or empty) input: keep the comments, one per line.
        const kept = [...comments.entries()]
            .sort((a, b) => a[0] - b[0])
            .map(([, text]) => text);
        return kept.length > 0 ? kept.join("\n") + "\n" : "\n";
    }

    let cur = "";
    let indent = 0;
    let paren = 0;
    let bracket = 0;
    let prev: Token | null = null;
    let prevUnaryMinus = false;
    let atLineStart = true;
    let afterOpenBrace = false;
    // Inside a dimension annotation (`Float[m/s^2]`): no spaces at all.
    let inDim = false;

    const indentStr = (): string => INDENT.repeat(indent + paren + bracket);

    const emitStandaloneComments = (fromLine: number, toLine: number): number => {
        let last = fromLine;
        for (let ln = fromLine + 1; ln < toLine; ln++) {
            const c = comments.get(ln);
            if (c !== undefined) {
                if (ln - last >= 2 && lines.length > 0 && !afterOpenBrace) lines.push("");
                lines.push(indentStr() + c);
                comments.delete(ln);
                last = ln;
            }
        }
        return last;
    };

    const newline = (next: Token | null): void => {
        if (prev !== null) {
            const c = comments.get(prev.line);
            if (c !== undefined) {
                cur = cur === "" ? c : cur + " " + c;
                comments.delete(prev.line);
            }
        }
        if (cur !== "") lines.push(cur.replace(/\s+$/, ""));
        cur = "";
        atLineStart = true;
        if (next !== null && prev !== null) {
            const anchor = emitStandaloneComments(prev.line, next.line);
            if (
                next.line - anchor >= 2 &&
                next.type !== "RBRACE" &&
                !afterOpenBrace &&
                lines.length > 0
            ) {
                lines.push("");
            }
        }
    };

    const emit = (tok: Token): void => {
        const unaryMinus = tok.type === "MINUS" && (prev === null || !VALUE_END.has(prev.type));
        if (atLineStart) {
            cur = indentStr();
            atLineStart = false;
        } else if (!inDim && needsSpace(prev, tok, prevUnaryMinus)) {
            cur += " ";
        }
        // STRING tokens carry the contents without quotes (see lexer.readString).
        cur += tok.type === "STRING" ? `"${tok.value}"` : tok.value;
        prev = tok;
        prevUnaryMinus = unaryMinus;
        afterOpenBrace = false;
    };

    // Header comments before the first token.
    {
        const first = tokens[0];
        let last = 0;
        for (let ln = 1; ln < first.line; ln++) {
            const c = comments.get(ln);
            if (c !== undefined) {
                if (ln - last >= 2 && lines.length > 0) lines.push("");
                lines.push(c);
                comments.delete(ln);
                last = ln;
            }
        }
        if (last > 0 && first.line - last >= 2) lines.push("");
    }

    for (let i = 0; i < tokens.length; i++) {
        const tok = tokens[i];
        const next = i + 1 < tokens.length ? tokens[i + 1] : null;
        switch (tok.type) {
            case "LBRACE": {
                if (next !== null && next.type === "RBRACE") {
                    // Empty block: `{}` stays together.
                    emit(tok);
                    i++;
                    cur += tokens[i].value;
                    prev = tokens[i];
                    prevUnaryMinus = false;
                    afterOpenBrace = false;
                    break;
                }
                emit(tok);
                indent++;
                afterOpenBrace = true;
                newline(next);
                break;
            }
            case "RBRACE": {
                indent = Math.max(0, indent - 1);
                if (!atLineStart) newline(tok);
                emit(tok);
                if (next !== null && next.type === "ELSE") {
                    i++;
                    emit(tokens[i]);
                    const afterElse = i + 1 < tokens.length ? tokens[i + 1] : null;
                    if (afterElse !== null && afterElse.type === "IF") {
                        i++;
                        emit(tokens[i]);
                    }
                } else {
                    newline(next);
                }
                break;
            }
            case "SEMICOLON": {
                emit(tok);
                newline(next);
                break;
            }
            case "LPAREN":
                paren++;
                emit(tok);
                break;
            case "RPAREN": {
                if (prev !== null && tok.line > prev.line && !atLineStart) newline(tok);
                paren = Math.max(0, paren - 1);
                emit(tok);
                break;
            }
            case "LBRACKET":
                bracket++;
                if (prev !== null && prev.type === "IDENT" && (prev.value === "Int" || prev.value === "Float")) inDim = true;
                emit(tok);
                break;
            case "RBRACKET": {
                if (prev !== null && tok.line > prev.line && !atLineStart) newline(tok);
                bracket = Math.max(0, bracket - 1);
                emit(tok);
                inDim = false;
                break;
            }
            default: {
                // Keep the author's line break inside parens, brackets, or braces.
                if (
                    prev !== null &&
                    tok.line > prev.line &&
                    (paren > 0 || bracket > 0 || indent > 0) &&
                    !atLineStart
                ) {
                    newline(tok);
                }
                emit(tok);
                break;
            }
        }
    }

    newline(null);

    // Trailing comments after the last token.
    const lastLine = prev !== null ? prev.line : 0;
    const trailing = [...comments.entries()]
        .filter(([ln]) => ln > lastLine)
        .sort((a, b) => a[0] - b[0]);
    let prevOutLine = lastLine;
    for (const [ln, text] of trailing) {
        if (ln - prevOutLine >= 2 && lines.length > 0) lines.push("");
        lines.push(indentStr() + text);
        prevOutLine = ln;
    }

    while (lines.length > 0 && lines[0] === "") lines.shift();
    const cleaned: string[] = [];
    for (const l of lines) {
        if (l === "" && (cleaned.length === 0 || cleaned[cleaned.length - 1] === "")) continue;
        cleaned.push(l);
    }
    while (cleaned.length > 0 && cleaned[cleaned.length - 1] === "") cleaned.pop();
    return cleaned.join("\n") + "\n";
}

export function isFormatted(source: string, file = "<input>"): boolean {
    return formatAI(source, file) === source;
}

function main(argv: string[]): number {
    const args = argv.slice(2);
    const check = args.includes("--check");
    const files = args.filter((a) => a !== "--check");
    if (files.length === 0) {
        console.error("usage: formatter [--check] <file.ai>...");
        return 2;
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
        } else {
            process.stdout.write(out);
        }
    }
    return rc;
}

if (require.main === module) {
    process.exit(main(process.argv));
}
