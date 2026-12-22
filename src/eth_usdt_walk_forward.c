/* Walk‑forward test for ETH/USDT paper strategy – Part D */
/* Freestanding C11 implementation, no libc dependencies */

#include <stddef.h>

/* Simple moving‑average crossover strategy:
 *   - window: number of periods for SMA
 *   - prices: array of closing prices (size n)
 *   - out_returns: caller‑allocated buffer to receive period returns
 * Returns the count of computed returns (n - window). */
size_t walk_forward_test(const double *prices, size_t n,
                         size_t window, double *out_returns)
{
    if (prices == 0 || out_returns == 0 || window == 0 || n <= window)
        return 0;

    /* Pre‑compute first SMA */
    double sum = 0.0;
    for (size_t i = 0; i < window; ++i)
        sum += prices[i];
    double sma = sum / (double)window;

    size_t out_idx = 0;
    for (size_t i = window; i < n; ++i) {
        double price = prices[i];
        /* Position: long if price > SMA, else flat */
        double ret = (price > sma) ? (price - prices[i-1]) / prices[i-1] : 0.0;
        out_returns[out_idx++] = ret;

        /* Update SMA for next step */
        sum += price;
        sum -= prices[i - window];
        sma = sum / (double)window;
    }
    return out_idx;
}

/* Export symbol for external linkage */
__attribute__((visibility("default")))
size_t eth_usdt_walk_forward(const double *prices, size_t n,
                             size_t window, double *out_returns)
{
    return walk_forward_test(prices, n, window, out_returns);
}
/* End of file */
