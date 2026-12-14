#include <stdint.h>
static int parse_ai_num(const char *s, int64_t *out) {
    if (!s || !out) return -1;
    *out = 0;
    for (; *s; ++s) {
        if (*s < '0' || *s > '9') return -2;
        *out = *out * 10 + (*s - '0');
    }
    return 0;
}
