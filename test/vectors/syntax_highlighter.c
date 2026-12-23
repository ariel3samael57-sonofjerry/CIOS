#include <stdio.h>
#include <string.h>
#include <assert.h>

typedef enum {
    TOK_IDENT,
    TOK_KEYWORD,
    TOK_NUMBER,
    TOK_STRING,
    TOK_COMMENT,
    TOK_PUNCT,
    TOK_EOF
} TokenType;

static TokenType classify(const char *s, size_t len) {
    if (len == 0) return TOK_EOF;
    if (s[0] == '"') return TOK_STRING;
    if (s[0] == '/' && len > 1 && s[1] == '/') return TOK_COMMENT;
    if (s[0] >= '0' && s[0] <= '9') return TOK_NUMBER;
    if (s[0] == '{' || s[0] == '}' || s[0] == ';' || s[0] == '(' || s[0] == ')') return TOK_PUNCT;
    if (len == 4 && memcmp(s, "void", 4) == 0) return TOK_KEYWORD;
    if (len == 3 && memcmp(s, "int", 3) == 0) return TOK_KEYWORD;
    return TOK_IDENT;
}

int main(void) {
    assert(classify("void", 4) == TOK_KEYWORD);
    assert(classify("int", 3) == TOK_KEYWORD);
    assert(classify("main", 4) == TOK_IDENT);
    assert(classify("42", 2) == TOK_NUMBER);
    assert(classify("\"str\"", 6) == TOK_STRING);
    assert(classify("// comment", 10) == TOK_COMMENT);
    assert(classify("{", 1) == TOK_PUNCT);
    assert(classify("", 0) == TOK_EOF);
    
    const char *code = "void main() { int x = 42; }";
    size_t i = 0;
    while (i < strlen(code)) {
        if (code[i] == ' ') { i++; continue; }
        size_t start = i;
        while (i < strlen(code) && code[i] != ' ' && code[i] != '(' && code[i] != ')' && code[i] != '{' && code[i] != '}' && code[i] != ';') i++;
        if (i == start) i++;
        TokenType t = classify(code + start, i - start);
        (void)t;
    }

    return 0;
}
