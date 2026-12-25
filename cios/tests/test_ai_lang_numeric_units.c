#include <stdio.h>
#include <string.h>
#include <assert.h>

/* Minimal stub for AI lang numeric literal parsing to test units */
typedef struct {
    double value;
    int has_unit;
    char unit[8];
} NumericLiteral;

int parse_numeric_literal(const char *input, NumericLiteral *out) {
    if (!input || !out) return -1;
    out->has_unit = 0;
    out->unit[0] = '\0';
    
    char *endptr;
    out->value = strtod(input, &endptr);
    
    if (*endptr != '\0') {
        if (isalpha((unsigned char)*endptr)) {
            size_t len = strlen(endptr);
            if (len > 7) return -1;
            memcpy(out->unit, endptr, len);
            out->unit[len] = '\0';
            out->has_unit = 1;
        } else {
            return -1;
        }
    }
    return 0;
}

int main(void) {
    NumericLiteral nl;
    
    assert(parse_numeric_literal("42", &nl) == 0);
    assert(nl.value == 42.0);
    assert(!nl.has_unit);
    
    assert(parse_numeric_literal("100ms", &nl) == 0);
    assert(nl.value == 100.0);
    assert(nl.has_unit);
    assert(strcmp(nl.unit, "ms") == 0);
    
    assert(parse_numeric_literal("invalid", &nl) != 0);
    
    return 0;
}
