#include <stdbool.h>

/* paper-only Parabolic SAR trailing (no mainnet, no keys) */
double sar_step(double sar, double ep, double af, double price, bool is_long, double max_af) {
    double next = sar + af * (ep - sar);
    if (is_long) {
        if (price > ep) { ep = price; if (af < max_af) af += 0.02; }
        if (price < next) next = sar;
    } else {
        if (price < ep) { ep = price; if (af < max_af) af += 0.02; }
        if (price > next) next = sar;
    }
    return next;
}
