#include <stdint.h>

int walkforward_mean_reversion_pairs(void) {
    /* paper ETH/BTC only; no mainnet, no keys */
    double eth[4] = {1.0, 1.05, 0.95, 1.0};
    double btc[4] = {1.0, 0.95, 1.05, 1.0};
    double spread[4];
    for (int i = 0; i < 4; i++) spread[i] = eth[i] - btc[i];
    double mean = 0.0;
    for (int i = 0; i < 4; i++) mean += spread[i];
    mean /= 4.0;
    int crossings = 0;
    for (int i = 1; i < 4; i++)
        if ((spread[i-1] > mean) != (spread[i] > mean)) crossings++;
    return crossings >= 2 ? 0 : 1; /* pass if mean-reversion observed */
}
