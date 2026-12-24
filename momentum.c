/* SPDX-License-Identifier: MIT */
/* Cross-asset momentum indicator for paper strategy.
 *
 * Compute the momentum of a basket of assets over a given look‑back period.
 * The price data is expected to be stored in a flat array where each asset's
 * samples are contiguous, newest sample first. For asset j (0‑based) the price
 * at offset k (0 ≤ k ≤ period) is at:
 *
 *     prices[j * (period + 1) + k]
 *
 * basket_weights must contain n entries that sum to 1.0 (no validation is
 * performed to keep the kernel freestanding). The function returns the
 * relative change of the weighted basket price between the current sample
 * (k = 0) and the sample period steps ago (k = period). If the past weighted
 * price is zero the function returns 0.0 to avoid division by zero.
 *
 * This implementation uses only plain C11 and does not depend on any libc
 * facilities, making it suitable for the freestanding kernel target.
 */

double cross_asset_momentum(const double *prices,
                            const double *basket_weights,
                            unsigned long n,
                            unsigned long period)
{
    double cur = 0.0;
    double past = 0.0;
    unsigned long i;

    /* Guard against zero period which would cause division by zero. */
    if (period == 0 || n == 0) {
        return 0.0;
    }

    for (i = 0; i < n; ++i) {
        double w = basket_weights[i];
        const double *p = prices + i * (period + 1);
        cur  += w * p[0];
        past += w * p[period];
    }

    if (past == 0.0) {
        return 0.0;
    }

    return (cur - past) / past;
}
/* End of cross_asset_momentum */
