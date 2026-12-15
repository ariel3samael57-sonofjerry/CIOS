#include <stddef.h>

int kraken_parse_weights(const char *cfg, double *weights, size_t n) {
    if (!cfg || !weights || n == 0) return 0;
    size_t i = 0;
    const char *p = cfg;
    while (*p && i < n) {
        if (*p >= '0' && *p <= '9') {
            weights[i] = (*p - '0') * 0.1;
            i++;
        }
        p++;
    }
    return i == n;
}
