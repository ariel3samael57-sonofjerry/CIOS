#include <assert.h>

static double scale_on_drawdown(double peak, double current, double max_dd) {
    double dd = (peak - current) / peak;
    if (dd > max_dd) return 0.0;
    return 1.0 - (dd / max_dd);
}

int main(void) {
    assert(scale_on_drawdown(100.0, 95.0, 0.1) > 0.4);
    assert(scale_on_drawdown(100.0, 80.0, 0.1) == 0.0);
    assert(scale_on_drawdown(100.0, 100.0, 0.2) == 1.0);
    return 0;
}
