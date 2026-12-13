#include <stdint.h>

uint32_t walk_forward_reopt_freq(uint32_t window, uint32_t step, uint32_t reopt_every) {
    uint32_t periods = 0;
    for (uint32_t i = window; i + step <= 10000; i += step) {
        if ((i - window) % reopt_every == 0) {
            periods++;
        }
    }
    return periods;
}
/* walk_forward.c - Simple walk‑forward backtest framework
 *
 * This file provides a minimal, freestanding C11 implementation for
 * splitting a time‑series dataset into overlapping training / testing
 * windows and aggregating the results of a user‑supplied evaluation
 * callback.  It is intended for use on testnet snapshots only; no
 * network calls, secrets or live trading are performed.
 *
 * The design follows the CIOS kernel guidelines: no libc, static
 * allocation only, and all symbols are prefixed with wf_ to avoid
 * namespace collisions.
 */

/* Types ------------------------------------------------------------------- */

/* Result of a single evaluation run.  Extend as needed for the
 * strategy under test. */
typedef struct {
    double profit;      /* Net profit for the test window */
    double max_drawdown;/* Maximum drawdown observed */
    unsigned trades;   /* Number of trades executed */
} wf_result_t;

/* Callback prototype: evaluate a strategy on a training slice and
 * return a result for the subsequent test slice.  The caller supplies
 * pointers to the data arrays; the callback must not modify them. */
typedef wf_result_t (*wf_evaluator_t)(
    const double *train_data, unsigned train_len,
    const double *test_data,  unsigned test_len);

/* Aggregated statistics across all windows. */
typedef struct {
    double total_profit;
    double avg_drawdown;
    unsigned total_trades;
    unsigned windows;
} wf_aggregate_t;

/* Functions --------------------------------------------------------------- */

/* Walk‑forward backtest driver.
 *
 * Parameters
 *   data          - pointer to the full data series (e.g., price history)
 *   data_len      - number of elements in data
 *   train_len     - length of each training window
 *   test_len      - length of each testing window
 *   step          - number of elements to advance after each window
 *   eval          - user‑provided evaluation callback
 *
 * Returns an aggregated result structure.  If the configuration would
 * produce no windows, all fields are zero.
 */
static inline wf_aggregate_t wf_backtest(
    const double *data, unsigned data_len,
    unsigned train_len, unsigned test_len,
    unsigned step, wf_evaluator_t eval)
{
    wf_aggregate_t agg = {0};
    unsigned pos = 0;

    while (pos + train_len + test_len <= data_len) {
        const double *train = data + pos;
        const double *test  = data + pos + train_len;

        wf_result_t res = eval(train, train_len, test, test_len);\n+        agg.total_profit   += res.profit;\n+        agg.avg_drawdown   += res.max_drawdown;\n+        agg.total_trades   += res.trades;\n+        agg.windows        += 1;\n+\n+        pos += step;\n+    }\n+\n+    if (agg.windows) {\n+        agg.avg_drawdown /= (double)agg.windows;\n+    }\n+    return agg;\n+}\n+\n+/* Example stub evaluator – replace with real strategy logic. */
static wf_result_t wf_dummy_evaluator(
    const double *train_data, unsigned train_len,
    const double *test_data,  unsigned test_len)
{
    (void)train_data; (void)train_len; (void)test_data; (void)test_len;
    wf_result_t r = {0.0, 0.0, 0U};\n+    return r;\n+}\n+\n+/* End of walk_forward.c */
