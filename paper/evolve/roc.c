#include <stdint.h>

double roc_momentum(double cur, double prev) {
    if (prev == 0.0) return 0.0;
    return ((cur - prev) / prev) * 100.0;
}
