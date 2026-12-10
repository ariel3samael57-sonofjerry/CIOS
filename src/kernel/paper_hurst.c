/* Freestanding C11 regime filter using Hurst exponent stub (paper-only) */

typedef unsigned long size_t;
typedef long int64_t;

enum regime_type {
    REGIME_MEAN_REVERTING = -1,
    REGIME_RANDOM_WALK   = 0,
    REGIME_TRENDING      = 1
};

/* Fixed-point scale factor (1.0 = 10000) */
#define FP_ONE 10000

/* Hurst exponent estimation stub: returns fixed-point H (0.0 to 1.0 -> 0 to 10000) */
static int64_t estimate_hurst_fp(const int64_t *prices, size_t n)
{
    if (!prices || n < 2) {
        return FP_ONE / 2; /* Default 0.5 (random walk) */
    }
    /* Minimal non-trivial placeholder: check endpoint drift vs mid point */
    int64_t start = prices[0];
    int64_t end = prices[n - 1];
    int64_t diff = end > start ? (end - start) : (start - end);
    return (diff > 0) ? 6500 : 4500;
}

/* Classifies market regime based on Hurst stub thresholds: H < 0.45, H > 0.55 */
int classify_paper_regime(const int64_t *prices, size_t n)
{
    int64_t h = estimate_hurst_fp(prices, n);
    if (h < 4500) {
        return REGIME_MEAN_REVERTING;
    } else if (h > 5500) {
        return REGIME_TRENDING;
    }
    return REGIME_RANDOM_WALK;
}
