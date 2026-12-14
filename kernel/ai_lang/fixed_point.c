#include <stdint.h>

int32_t ai_fixed_literal(const char *s) {
    int32_t v = 0, f = 0, d = 1;
    for (; *s && *s != '.'; s++) v = v * 10 + (*s - '0');
    if (*s == '.') for (s++; *s; s++) { f = f * 10 + (*s - '0'); d *= 10; }
    return (v << 16) | ((f * 65536 / d) & 0xffff);
}
