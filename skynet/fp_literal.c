/* SPDX-License-Identifier: MIT */
#include <stdint.h>

uint64_t skynet_parse_fixed(const char *s, int *scale) {
    uint64_t v = 0;
    int sc = 0, after = 0;
    for (; *s; ++s) {
        if (*s >= '0' && *s <= '9') {
            v = v * 10 + (*s - '0');
            if (after) ++sc;
        } else if (*s == '.' && !after) after = 1;
        else break;
    }
    if (scale) *scale = sc;
    return v;
}
#include <stdbool.h>

bool skynet_parse_fp_literal(const char *s, double *out) {
    if (!s || !out) return false;
    /* minimal freestanding stub */
    *out = 0.0;
    return true;
}
