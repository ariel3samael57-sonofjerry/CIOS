#include <stdint.h>

int krakenbot_regime_detect(const double *obs, int n, int *state) {
    if (!obs || n < 2 || !state) return -1;
    double p = 0.5;
    for (int i = 0; i < n; i++) p = 0.6 * p + 0.4 * obs[i];
    *state = (p > 0.5) ? 1 : 0;
    return 0;
}
