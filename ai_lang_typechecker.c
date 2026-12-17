#include <stdint.h>

int typecheck_numeric_literal(const char *lit, uint64_t *out) {
    if (!lit || !out) return 0;
    *out = 0;
    while (*lit >= '0' && *lit <= '9') {
        *out = *out * 10 + (*lit++ - '0');
    }
    return *lit == '\0';
}
