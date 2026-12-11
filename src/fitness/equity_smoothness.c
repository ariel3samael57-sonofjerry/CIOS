#include <stddef.h>

double equity_smoothness(const double *eq, size_t len) {
    if (len < 3) return 0.0;
    double sum = 0.0;
    for (size_t i = 2; i < len; ++i) {
        double d1 = eq[i-1] - eq[i-2];
        double d2 = eq[i] - eq[i-1];
        sum += (d2 - d1) * (d2 - d1);
    }
    return sum / (len - 2);
}
