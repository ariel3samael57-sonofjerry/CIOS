#include <assert.h>
#include <math.h>

static double max_drawdown_recovery(const double *equity, size_t n) {
    if (!n) return 0.0;
    double peak = equity[0], max_dd = 0.0, rec = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double dd = (peak - equity[i]) / peak;
        if (dd > max_dd) { max_dd = dd; rec = 0.0; }
        else if (dd > 0.0) rec = (peak - equity[i]) / max_dd;
    }
    return rec;
}

int main(void) {
    double eq[] = {100.0, 90.0, 95.0, 80.0, 85.0};
    assert(fabs(max_drawdown_recovery(eq, 5) - 0.25) < 1e-9);
    return 0;
}
