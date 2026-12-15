#include <stdint.h>

double parse_fp_literal(const char *s) {
    double v = 0.0, f = 0.1;
    int after = 0;
    for (; *s; ++s) {
        if (*s == '.') { after = 1; continue; }
        if (*s < '0' || *s > '9') break;
        if (!after) v = v * 10 + (*s - '0');
        else { v += (*s - '0') * f; f *= 0.1; }
    }
    return v;
}
