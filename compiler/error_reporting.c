#include <stdio.h>

void report_error(const char *message) {
    fprintf(stderr, "Error: %s\n", message);
}

void report_syntax_error(const char *file, int line, const char *message) {
    fprintf(stderr, "Syntax Error in %s at line %d: %s\n", file, line, message);
}

void report_missing_semicolon(const char *file, int line) {
    report_syntax_error(file, line, "Missing semicolon");
}

void report_unexpected_token(const char *file, int line, const char *token) {
    report_syntax_error(file, line, token);
}

void report_invalid_type(const char *file, int line, const char *type) {
    report_syntax_error(file, line, type);
}

void report_undefined_variable(const char *file, int line, const char *variable) {
    report_syntax_error(file, line, variable);
}
