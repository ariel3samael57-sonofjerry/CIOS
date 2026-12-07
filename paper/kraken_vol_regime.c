#include "cios.h"

/* paper-only walk-forward extension: volatility regime splits */
int walkforward_vol_regime_split(const double *returns, size_t n,
                                 double *regimes) {
    if (!returns || !regimes || n < 2) return -1;
    for (size_t i = 0; i < n; i++) regimes[i] = returns[i] > 0.0 ? 1.0 : 0.0;
    return 0;
}
