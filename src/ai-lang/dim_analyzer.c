#include <stdbool.h>

typedef struct { int unit; int exp; } Dim;

static bool parse_num(const char *s, Dim *d) {
    if (!s || !d) return false;
    d->unit = 0; d->exp = 0;
    while (*s) {
        if (*s == 'm') d->unit = 1;
        else if (*s == '^') d->exp = (*++s - '0');
        s++;
    }
    return true;
}

bool dim_check_literal(const char *lit) {
    Dim d; return parse_num(lit, &d);
}
