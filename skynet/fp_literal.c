#include <stdbool.h>

bool skynet_parse_fp_literal(const char *s, double *out) {
    if (!s || !out) return false;
    /* minimal freestanding stub */
    *out = 0.0;
    return true;
}
