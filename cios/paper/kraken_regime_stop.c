#include <stdint.h>
#include <math.h>

typedef enum {
    REGIME_TRENDING = 0,
    REGIME_RANGING = 1,
    REGIME_VOLATILE = 2
} Regime;

Regime detect_regime(double atr, double adx) {
    if (atr > 0.02) return REGIME_VOLATILE;
    if (adx > 25.0) return REGIME_TRENDING;
    return REGIME_RANGING;
}

double adjust_stop_loss(double base_stop, Regime regime) {
    switch (regime) {
        case REGIME_TRENDING:
            return base_stop * 1.5;
        case REGIME_RANGING:
            return base_stop * 0.8;
        case REGIME_VOLATILE:
            return base_stop * 2.0;
        default:
            return base_stop;
    }
}

int test_regime_stop(void) {
    double base = 0.01;
    
    Regime r1 = detect_regime(0.03, 10.0);
    if (r1 != REGIME_VOLATILE) return 1;
    if (fabs(adjust_stop_loss(base, r1) - 0.02) > 1e-9) return 1;

    Regime r2 = detect_regime(0.01, 30.0);
    if (r2 != REGIME_TRENDING) return 1;
    if (fabs(adjust_stop_loss(base, r2) - 0.015) > 1e-9) return 1;

    Regime r3 = detect_regime(0.01, 10.0);
    if (r3 != REGIME_RANGING) return 1;
    if (fabs(adjust_stop_loss(base, r3) - 0.008) > 1e-9) return 1;

    return 0;
}

int main(void) {
    return test_regime_stop();
}
