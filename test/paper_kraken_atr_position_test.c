#include <assert.h>
#include <math.h>

static double position_size(double equity, double atr, double risk_pct, double mult) {
    if (atr <= 0.0) return 0.0;
    double risk = equity * risk_pct;
    return risk / (atr * mult);
}

int main(void) {
    assert(fabs(position_size(10000.0, 2.0, 0.01, 1.5) - 33.333) < 0.01);
    assert(position_size(10000.0, 0.0, 0.01, 1.5) == 0.0);
    assert(position_size(5000.0, 5.0, 0.02, 2.0) == 10.0);
    return 0;
}
