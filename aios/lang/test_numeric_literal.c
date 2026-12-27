#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int parse_numeric_literal(const char *s, long *out) {
    if (!s || !*s) return -1;
    int neg = 0;
    if (*s == '-') { neg = 1; s++; }
    if (!*s) return -1;
    long val = 0;
    while (*s >= '0' && *s <= '9') {
        val = val * 10 + (*s - '0');
        s++;
    }
    if (*s != '\0') return -1;
    *out = neg ? -val : val;
    return 0;
}

int main(void) {
    long v;
    if (parse_numeric_literal("42", &v) != 0 || v != 42) return 1;
    if (parse_numeric_literal("-7", &v) != 0 || v != -7) return 1;
    if (parse_numeric_literal("0", &v) != 0 || v != 0) return 1;
    if (parse_numeric_literal("123abc", &v) == 0) return 1;
    if (parse_numeric_literal("", &v) == 0) return 1;
    if (parse_numeric_literal("-", &v) == 0) return 1;
    if (parse_numeric_literal("99999999999999999999", &v) == 0) return 1;
    return 0;
}
