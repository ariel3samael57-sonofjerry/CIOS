/*
 * Basic syntax highlighting rules for SEAL language in LSP stub
 */

#include <stdio.h>
#include <string.h>

typedef enum {
    SEAL_KEYWORD,
    SEAL_IDENTIFIER,
    SEAL_COMMENT,
    SEAL_STRING,
    SEAL_OPERATOR,
    SEAL_OTHER
} SyntaxType;

SyntaxType classify_token(const char* token) {
    if (strstr(token, "if") || strstr(token, "else") || strstr(token, "for")) {
        return SEAL_KEYWORD;
    } else if (isalpha(*token)) {
        return SEAL_IDENTIFIER;
    } else if (*token == '/' && *(token + 1) == '*') {
        return SEAL_COMMENT;
    } else if (*token == '"') {
        return SEAL_STRING;
    } else if (strchr("+-*/=<>", *token)) {
        return SEAL_OPERATOR;
    }
    return SEAL_OTHER;
}

