#include <stddef.h>

size_t max_drawdown_recovery(const double *eq, size_t n) {
    if (!eq || n < 2) return 0;
    double peak = eq[0];
    size_t rec = 0, max_rec = 0;
    for (size_t i = 1; i < n; ++i) {
        if (eq[i] > peak) { peak = eq[i]; rec = 0; }
        else { ++rec; if (rec > max_rec) max_rec = rec; }
    }
    return max_rec;
}
