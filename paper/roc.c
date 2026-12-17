#include <stdint.h>

static inline int64_t roc_osc(int64_t cur, int64_t prev) {
    if (prev == 0) return 0;
    return ((cur - prev) * 10000) / prev;
}

int64_t paper_roc(int64_t *series, int len) {
    if (len < 2) return 0;
    return roc_osc(series[len-1], series[len-2]);
}
#include <stdbool.h>

double paper_roc(double current, double prev) {
    if (prev == 0.0) return 0.0;
    return ((current - prev) / prev) * 100.0;
}
/* paper-only rate-of-change oscillator (testnet) */
double paper_roc(double cur, double prev) {
    if (prev == 0.0) return 0.0;
    return (cur - prev) / prev;
}
