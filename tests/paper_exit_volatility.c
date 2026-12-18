#include <assert.h>

int exit_on_volatility(double entry, double current, double vol) {
    if (vol > 0.05) return 1;
    double ch = (current - entry) / entry;
    return (ch < -0.02 || ch > 0.03) ? 1 : 0;
}

int main(void) {
    assert(exit_on_volatility(100.0, 101.0, 0.01) == 0);
    assert(exit_on_volatility(100.0, 97.0, 0.01) == 1);
    assert(exit_on_volatility(100.0, 103.5, 0.01) == 1);
    assert(exit_on_volatility(100.0, 100.5, 0.06) == 1);
    return 0;
}
