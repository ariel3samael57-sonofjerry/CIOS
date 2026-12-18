#include <stddef.h>

/* Simple walk-forward validation for a pivot-point trading strategy.
 * `prices` is an array of price samples.
 * `len`   is the total number of samples.
 * `window` defines the size of each walk-forward segment (must be >0).
 * `out_score` receives the average profit per trade (in price units).
 * Returns 0 on success, non-zero on error (e.g., invalid arguments). */
int walk_forward_validate(const double *prices, size_t len,
                          size_t window, double *out_score)
{
    if (!prices || !out_score || window == 0 || len < window * 2)
        return -1;

    double total_profit = 0.0;
    size_t trade_count = 0;

    /* Walk forward: each segment after the first is a test set. */
    for (size_t start = window; start + window <= len; start += window) {
        /* Simple pivot detection in the test segment:
         * A low pivot is a point lower than its immediate neighbours.
         * A high pivot is a point higher than its immediate neighbours.
         * We simulate buying at each low pivot and selling at the next high pivot. */
        const double *segment = prices + start;
        size_t seg_len = window;
        int holding = 0;
        double entry_price = 0.0;

        for (size_t i = 1; i + 1 < seg_len; ++i) {
            double prev = segment[i - 1];
            double cur  = segment[i];
            double next = segment[i + 1];

            if (!holding && cur < prev && cur < next) {
                /* low pivot - enter long */
                holding = 1;
                entry_price = cur;
            } else if (holding && cur > prev && cur > next) {
                /* high pivot - exit long */
                total_profit += cur - entry_price;
                ++trade_count;
                holding = 0;
            }
        }

        /* If still holding at end of segment, close at last price. */
        if (holding) {
            total_profit += segment[seg_len - 1] - entry_price;
            ++trade_count;
        }
    }

    *out_score = (trade_count == 0) ? 0.0 : total_profit / (double)trade_count;
    return 0;
}

/* End of file */
