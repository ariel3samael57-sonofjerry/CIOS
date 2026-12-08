#include <math.h>
static double cci(const double *tp, const double *sma, const double *md, int n) {
    if (n <= 0 || md[n-1] == 0.0) return 0.0;
    return (tp[n-1] - sma[n-1]) / (0.015 * md[n-1]);
}
/* paper-only indicator: Paper or testnet only. No mainnet, no real wallets or keys, no secrets, no start-live. */
static double cci(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}
