#include <stdint.h>

typedef enum {
    REGIME_TRENDING = 0,
    REGIME_RANGING = 1,
    REGIME_VOLATILE = 2
} Regime;

typedef struct {
    float trend;
    float mean_reversion;
    float volatility;
} Weights;

Weights compute_weights(Regime regime) {
    Weights w = {0.0f, 0.0f, 0.0f};
    switch (regime) {
        case REGIME_TRENDING:
            w.trend = 0.6f;
            w.mean_reversion = 0.2f;
            w.volatility = 0.2f;
            break;
        case REGIME_RANGING:
            w.trend = 0.2f;
            w.mean_reversion = 0.6f;
            w.volatility = 0.2f;
            break;
        case REGIME_VOLATILE:
            w.trend = 0.2f;
            w.mean_reversion = 0.2f;
            w.volatility = 0.6f;
            break;
        default:
            w.trend = 1.0f / 3.0f;
            w.mean_reversion = 1.0f / 3.0f;
            w.volatility = 1.0f / 3.0f;
            break;
    }
    return w;
}

Regime detect_regime(float adx, float atr_pct) {
    if (atr_pct > 0.05f) return REGIME_VOLATILE;
    if (adx > 25.0f) return REGIME_TRENDING;
    return REGIME_RANGING;
}
