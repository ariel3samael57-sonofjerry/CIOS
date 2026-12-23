#include "dim_validator.h"

/* Helper: skip whitespace */
static const char *skip_ws(const char *p) {
    while (*p == ' ' || *p == '\t' || *p == '\n' || *p == '\r')
        p++;
    return p;
}

/* Helper: parse integer exponent, returns pointer after number */
static const char *parse_int(const char *p, int *out) {
    int sign = 1;
    if (*p == '+') {
        p++;
    } else if (*p == '-') {
        sign = -1;
        p++;
    }
    if (*p < '0' || *p > '9')
        return NULL;
    int val = 0;
    while (*p >= '0' && *p <= '9') {
        val = val * 10 + (*p - '0');
        p++;
    }
    *out = sign * val;
    return p;
}

/* Helper: match a base unit, returns pointer after unit or NULL */
static const char *match_base(const char *p) {
    static const char *bases[] = {
        "m", "kg", "s", "A", "K", "mol", "cd"
    };
    for (size_t i = 0; i < sizeof(bases)/sizeof(bases[0]); ++i) {
        const char *b = bases[i];
        const char *q = p;
        while (*b && *q == *b) { b++; q++; }
        if (*b == '\0')
            return q;
    }
    return NULL;
}

int dim_validate(const char *expr) {
    const char *p = expr;
    p = skip_ws(p);
    if (!*p) return -1; /* empty */

    /* Expect first unit */
    const char *next = match_base(p);
    if (!next) return -1;
    p = next;

    /* Optional exponent */
    if (*p == '^') {
        p++;
        int exp;
        const char *after = parse_int(p, &exp);
        if (!after) return -1;
        p = after;
    }

    while (1) {
        p = skip_ws(p);
        if (!*p) break;

        /* Operator */
        if (*p == '*' || *p == '.' || *p == '/') {
            p++;
        } else {
            return -1;
        }

        p = skip_ws(p);
        next = match_base(p);
        if (!next) return -1;
        p = next;

        if (*p == '^') {
            p++;
            int exp;
            const char *after = parse_int(p, &exp);
            if (!after) return -1;
            p = after;
        }
    }

    return 0;
}
