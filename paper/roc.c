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
