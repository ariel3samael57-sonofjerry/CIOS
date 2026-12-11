#include <stdint.h>
static double variable_slippage(double price, double vol) {
    return price * (1.0 + 0.0005 * vol);
}
int walkforward_backtest(const double *prices, int n, double *equity) {
    if (!prices || n < 2 || !equity) return -1;
    double e = 10000.0;
    for (int i = 1; i < n; ++i) {
        double p = variable_slippage(prices[i], prices[i] - prices[i-1]);
        e *= (p > prices[i-1]) ? 1.001 : 0.999;
        equity[i] = e;
    }
    return 0;
}
