#include <assert.h>
#include <math.h>

static double slippage_model(double qty, double vol) {
    return qty * 0.0005 * (1.0 + vol);
}

int main(void) {
    double s = slippage_model(100.0, 0.2);
    assert(fabs(s - 0.06) < 1e-9);
    s = slippage_model(0.0, 1.0);
    assert(s == 0.0);
    return 0;
}
