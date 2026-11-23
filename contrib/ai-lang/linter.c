#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/*
 * AI lang linter.
 *
 * Part A (job #386) established this API and the self-test harness with a
 * minimal checker that accepted everything. Part B (job #387) adds the
 * actual rules:
 *
 *   1. Balanced delimiters: every `{`, `(`, `[` must be closed by its
 *      match, in the right order. The scan is comment- and string-aware,
 *      so braces inside `//` comments and "..." strings do not count.
 *   2. Unterminated string: a `"` with no closing `"` before EOF. (AI lang
 *      strings may span lines, matching the lexer, so only EOF ends one
 *      without a close.)
 *   3. Symbolic logical operators `&&` / `||` are forbidden (compiler
 *      error AI0013): ai uses the `and` / `or` keywords instead.
 *
 * This is a lightweight checker, not a parser: it does not verify grammar,
 * types, or names. It reports the first problem found, with its line.
 *
 * Build the self-tests:  cc -std=c11 -DAI_LANG_TEST -o lint-test linter.c
 * Build the CLI:        cc -std=c11 -DAI_LANG_LINT_CLI -o lint linter.c
 * (See tests/lint, which does both.)
 */

typedef enum {
    AI_LANG_OK,
    AI_LANG_ERR_SYNTAX,
    AI_LANG_ERR_SEMANTIC,
    AI_LANG_ERR_IO
} ai_lang_status_t;

typedef struct {
    const char *file;
    int line;
    const char *message;
} ai_lang_error_t;

/* Buffer for errors that need a formatted detail (which delimiter, where it
 * opened). Single-threaded tool; one static buffer is enough. */
static char ai_lang_msg_buf[160];

static void set_error(ai_lang_error_t *err, int line, const char *message) {
    if (err) {
        err->file = "unknown";
        err->line = line;
        err->message = message;
    }
}

#define AI_LANG_MAX_DEPTH 256

ai_lang_status_t ai_lang_lint(const char *code, ai_lang_error_t *err) {
    if (!code) {
        set_error(err, 0, "null input");
        return AI_LANG_ERR_IO;
    }

    char stack[AI_LANG_MAX_DEPTH];
    int stack_line[AI_LANG_MAX_DEPTH];
    int depth = 0;
    int line = 1;
    int in_string = 0;
    int string_line = 0;
    size_t i = 0;

    while (code[i] != '\0') {
        char c = code[i];

        if (c == '\n') {
            line++;
            i++;
            continue;
        }

        /* `//` comment to end of line (only outside strings). */
        if (!in_string && c == '/' && code[i + 1] == '/') {
            while (code[i] != '\0' && code[i] != '\n') i++;
            continue;
        }

        if (c == '"') {
            if (in_string) {
                in_string = 0;
            } else {
                in_string = 1;
                string_line = line;
            }
            i++;
            continue;
        }

        if (in_string) {
            i++;
            continue;
        }

        /* Symbolic logical operators are banned (AI0013). */
        if ((c == '&' && code[i + 1] == '&') || (c == '|' && code[i + 1] == '|')) {
            snprintf(ai_lang_msg_buf, sizeof(ai_lang_msg_buf),
                     "symbolic logical operator '%.2s' is forbidden (AI0013); use 'and' / 'or'",
                     code + i);
            set_error(err, line, ai_lang_msg_buf);
            return AI_LANG_ERR_SYNTAX;
        }

        if (c == '{' || c == '(' || c == '[') {
            if (depth >= AI_LANG_MAX_DEPTH) {
                set_error(err, line, "delimiter nesting too deep");
                return AI_LANG_ERR_SYNTAX;
            }
            stack[depth] = c;
            stack_line[depth] = line;
            depth++;
            i++;
            continue;
        }

        if (c == '}' || c == ')' || c == ']') {
            char want = (c == '}') ? '{' : (c == ')') ? '(' : '[';
            if (depth == 0) {
                snprintf(ai_lang_msg_buf, sizeof(ai_lang_msg_buf),
                         "unmatched closing '%c'", c);
                set_error(err, line, ai_lang_msg_buf);
                return AI_LANG_ERR_SYNTAX;
            }
            if (stack[depth - 1] != want) {
                snprintf(ai_lang_msg_buf, sizeof(ai_lang_msg_buf),
                         "closing '%c' does not match '%c' opened on line %d",
                         c, stack[depth - 1], stack_line[depth - 1]);
                set_error(err, line, ai_lang_msg_buf);
                return AI_LANG_ERR_SYNTAX;
            }
            depth--;
            i++;
            continue;
        }

        i++;
    }

    if (in_string) {
        set_error(err, string_line, "unterminated string literal");
        return AI_LANG_ERR_SYNTAX;
    }
    if (depth > 0) {
        snprintf(ai_lang_msg_buf, sizeof(ai_lang_msg_buf),
                 "unclosed '%c' opened on line %d", stack[depth - 1], stack_line[depth - 1]);
        set_error(err, stack_line[depth - 1], ai_lang_msg_buf);
        return AI_LANG_ERR_SYNTAX;
    }
    return AI_LANG_OK;
}

#ifdef AI_LANG_TEST

static int tests_passed = 0;
static int tests_failed = 0;

static void assert_status(ai_lang_status_t actual, ai_lang_status_t expected, const char *msg) {
    if (actual == expected) {
        tests_passed++;
    } else {
        tests_failed++;
        printf("FAIL: %s (expected %d, got %d)\n", msg, expected, actual);
    }
}

static void assert_line(int actual, int expected, const char *msg) {
    if (actual == expected) {
        tests_passed++;
    } else {
        tests_failed++;
        printf("FAIL: %s (expected line %d, got %d)\n", msg, expected, actual);
    }
}

int main(void) {
    ai_lang_error_t err;

    /* Part A tests (kept). */
    assert_status(ai_lang_lint(NULL, &err), AI_LANG_ERR_IO, "null input");
    assert_status(ai_lang_lint("", &err), AI_LANG_OK, "empty string");
    assert_status(ai_lang_lint("hello\nworld\n", &err), AI_LANG_OK, "valid code");
    assert_status(ai_lang_lint("   \n\t\n", &err), AI_LANG_OK, "whitespace only");
    assert_status(ai_lang_lint("test", &err), AI_LANG_OK, "single line");

    /* Part B: balanced delimiters. */
    assert_status(ai_lang_lint("fn f() -> Int {\n    let x: Int = (1 + [2 * 3]) - 4;\n    return x;\n}\n", &err),
                  AI_LANG_OK, "balanced nested delimiters");
    assert_status(ai_lang_lint("fn f() -> Int {\n    return 1;\n}\n}\n", &err),
                  AI_LANG_ERR_SYNTAX, "unmatched closing brace");
    assert_status(ai_lang_lint("fn f() -> Int {\n    return 1;\n", &err),
                  AI_LANG_ERR_SYNTAX, "unclosed brace");
    ai_lang_lint("fn f() -> Int {\n    return 1;\n", &err);
    assert_line(err.line, 1, "unclosed brace reports the opener line");
    assert_status(ai_lang_lint("fn f() -> Int {\n    let x: Int = (1 + 2];\n    return x;\n}\n", &err),
                  AI_LANG_ERR_SYNTAX, "mismatched delimiters");
    ai_lang_lint("fn f() -> Int {\n    return 1;\n}\n}\n", &err);
    assert_line(err.line, 4, "unmatched closing reports its own line");

    /* Part B: strings. */
    assert_status(ai_lang_lint("let s: String = \"abc;\n", &err),
                  AI_LANG_ERR_SYNTAX, "unterminated string");
    assert_status(ai_lang_lint("fn f() -> String {\n    let s: String = \"}{\";\n    return s;\n}\n", &err),
                  AI_LANG_OK, "braces inside a string are ignored");
    assert_status(ai_lang_lint("let s: String = \"a\nb\";\n", &err),
                  AI_LANG_OK, "string may span lines");
    assert_status(ai_lang_lint("let s: String = \"http://x\";\n", &err),
                  AI_LANG_OK, "// inside a string is not a comment");

    /* Part B: comments. */
    assert_status(ai_lang_lint("fn f() -> Int {\n    // } {\n    return 1;\n}\n", &err),
                  AI_LANG_OK, "braces inside a comment are ignored");
    assert_status(ai_lang_lint("fn f() -> Int {\n    // don't \" quote\n    return 1;\n}\n", &err),
                  AI_LANG_OK, "quote inside a comment does not open a string");

    /* Part B: symbolic logical operators (AI0013). */
    assert_status(ai_lang_lint("fn f(x: Bool, y: Bool) -> Bool {\n    return x && y;\n}\n", &err),
                  AI_LANG_ERR_SYNTAX, "&& is forbidden");
    assert_status(ai_lang_lint("fn f(x: Bool, y: Bool) -> Bool {\n    return x || y;\n}\n", &err),
                  AI_LANG_ERR_SYNTAX, "|| is forbidden");
    assert_status(ai_lang_lint("fn f(x: Bool, y: Bool) -> Bool {\n    return x and y;\n}\n", &err),
                  AI_LANG_OK, "and keyword is fine");
    assert_status(ai_lang_lint("fn f(x: Bool, y: Bool) -> Bool {\n    return x or y;\n}\n", &err),
                  AI_LANG_OK, "or keyword is fine");
    assert_status(ai_lang_lint("fn f() -> Int {\n    // x && y in a comment\n    return 1;\n}\n", &err),
                  AI_LANG_OK, "&& inside a comment is ignored");

    printf("Tests passed: %d, failed: %d\n", tests_passed, tests_failed);
    return tests_failed > 0 ? 1 : 0;
}

#endif /* AI_LANG_TEST */

#ifdef AI_LANG_LINT_CLI

static char *read_file(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) return NULL;
    if (fseek(f, 0, SEEK_END) != 0) { fclose(f); return NULL; }
    long len = ftell(f);
    if (len < 0) { fclose(f); return NULL; }
    if (fseek(f, 0, SEEK_SET) != 0) { fclose(f); return NULL; }
    char *buf = (char *)malloc((size_t)len + 1);
    if (!buf) { fclose(f); return NULL; }
    if (len > 0 && fread(buf, 1, (size_t)len, f) != (size_t)len) {
        free(buf);
        fclose(f);
        return NULL;
    }
    buf[len] = '\0';
    fclose(f);
    return buf;
}

int main(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr, "usage: %s <file.ai>...\n", argv[0]);
        return 2;
    }
    int failed = 0;
    for (int a = 1; a < argc; a++) {
        char *code = read_file(argv[a]);
        if (!code) {
            fprintf(stderr, "%s: cannot read file\n", argv[a]);
            failed = 1;
            continue;
        }
        ai_lang_error_t err;
        ai_lang_status_t st = ai_lang_lint(code, &err);
        if (st != AI_LANG_OK) {
            fprintf(stderr, "%s:%d: %s\n", argv[a], err.line, err.message);
            failed = 1;
        }
        free(code);
    }
    return failed ? 1 : 0;
}

#endif /* AI_LANG_LINT_CLI */
