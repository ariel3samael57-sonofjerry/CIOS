#include <stdint.h>

static double walkforward_slippage(const double *prices, size_t n, double vol)
{
    if (n < 2) return 0.0;
    double sum = 0.0;
    for (size_t i = 1; i < n; ++i) {
        double ret = (prices[i] - prices[i-1]) / prices[i-1];
        double slip = ret * vol * 0.5;
        sum += slip > 0 ? slip : -slip;
    }
    return sum / (n - 1);
}
