#include <stdint.h>

/* MYST paper sleeve: LP vs hold vs sell at earnings rate */
int myst_paper_sleeve(double earnings_myst, double pool_tvl, double* out) {
    if (pool_tvl < 50000.0) return 0;
    double hold = earnings_myst * 0.129;
    double sell = hold * 0.997; /* gas */
    double lp = hold * 1.02; /* fees - IL sim */
    out[0] = lp;
    out[1] = hold;
    out[2] = sell;
    return (lp > hold && lp > sell) ? 1 : 0;
}
