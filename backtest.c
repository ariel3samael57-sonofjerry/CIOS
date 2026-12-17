#include <stdint.h>
int volume_breakout_backtest(const int32_t *prices, const int32_t *vols, int n) {
  if (n < 2) return 0;
  int32_t avgv = 0;
  for (int i = 0; i < n-1; i++) avgv += vols[i];
  avgv /= (n-1);
  if (prices[n-1] > prices[n-2] && vols[n-1] > avgv) return 1;
  return 0;
}
#include <stdint.h>

int32_t backtest_corr_breakout(const int32_t *prices, int32_t n) {
    if (n < 2) return 0;
    int32_t sum = 0;
    for (int32_t i = 1; i < n; i++) {
        int32_t d = prices[i] - prices[i-1];
        if (d > 0) sum += d;
    }
    return sum;
}
#include <stdint.h>

static int32_t ema(int32_t prev, int32_t price, int32_t alpha) {
    return prev + ((price - prev) * alpha >> 8);
}

int walkforward_dual_ema(int32_t *prices, int n) {
    if (n < 2) return 0;
    int32_t fast = prices[0], slow = prices[0];
    for (int i = 1; i < n; i++) {
        fast = ema(fast, prices[i], 32);
        slow = ema(slow, prices[i], 8);
        if ((fast > slow) != (prices[i-1] > slow)) return 1; /* regime flip */
    }
    return 0;
}
#include <stdint.h>
static int32_t mean_rev(int32_t *p, int n, int32_t lo, int32_t hi) {
    int32_t pos = 0, pnl = 0;
    for (int i = 1; i < n; i++) {
        if (p[i] < lo && pos <= 0) { pos = 1; pnl -= p[i]; }
        else if (p[i] > hi && pos >= 0) { pos = -1; pnl += p[i]; }
    }
    if (pos > 0) pnl += p[n-1];
    else if (pos < 0) pnl -= p[n-1];
    return pnl;
}
int main(void) { return 0; }
/* walk-forward backtest loop
 * ------------------------------------------------------------
 * This file implements a simple walk‑forward backtest driver for
 * strategies that operate on saved market snapshots.  It is
 * freestanding C11 and does not depend on any libc facilities.
 *
 * The driver expects the following external symbols to be provided
 * by the surrounding kernel or test harness:
 *
 *   struct snapshot { /* opaque market data * / };
 *   typedef struct snapshot snapshot_t;
 *
 *   // Load a snapshot from storage; returns NULL on failure.
 *   const snapshot_t *load_snapshot(const char *path);
 *
 *   // Strategy interface – initialise with training data and
 *   // produce a performance metric for a test snapshot.
 *   typedef struct {
 *       void (*train)(const snapshot_t *train_set, size_t train_len);
 *       double (*evaluate)(const snapshot_t *test_snapshot);
 *   } strategy_t;
 *
 *   // Low‑level CSV output; the kernel provides a byte‑wise writer.
 *   void csv_write_line(const char *line, size_t len);
 *
 * The walk‑forward loop walks a sliding window over the snapshot
 * array, training on a fixed number of snapshots and testing on the
 * next one.  Results are emitted as CSV rows:
 *
 *   window_start,window_end,test_snapshot,metric
 *
 * No dynamic allocation is performed; all buffers are stack‑based.
 */

#include <stddef.h>

/* Configuration constants – can be tuned by the caller. */
enum {
    TRAIN_WINDOW = 30,   /* number of snapshots used for training */
    MAX_PATH_LEN = 128, /* maximum length of snapshot path strings */
    CSV_BUF_LEN  = 256  /* temporary buffer for CSV line */
};

/* Helper: convert a double to a short decimal string.
 * This implementation avoids sprintf; it uses a very small
 * fixed‑point conversion sufficient for backtest reporting.
 */
static void dtoa(double v, char *buf, size_t buflen)
{
    /* Scale to 4 decimal places, round, and split integer/fraction. */
    long long scaled = (long long)(v * 10000.0 + (v >= 0 ? 0.5 : -0.5));
    long long int_part = scaled / 10000;
    long long frac_part = scaled % 10000;
    if (frac_part < 0) frac_part = -frac_part;

    /* Write integer part. */
    char tmp[32];
    size_t pos = 0;
    if (int_part == 0) {
        tmp[pos++] = '0';
    } else {
        long long ip = int_part;
        char rev[32];
        size_t revpos = 0;
        while (ip != 0 && revpos < sizeof(rev)) {
            rev[revpos++] = '0' + (char)(ip % 10);
            ip /= 10;
        }
        while (revpos--) {
            tmp[pos++] = rev[revpos];
        }
    }
    tmp[pos++] = '.';
    /* Write fractional part with leading zeros. */
    for (int i = 3; i >= 0; --i) {
        tmp[pos++] = '0' + (char)((frac_part / (long long)pow10(i)) % 10);
    }
    if (pos < buflen) {
        for (size_t i = 0; i < pos; ++i) buf[i] = tmp[i];
        buf[pos] = '\\0';
    }
}

/* Helper: integer power of 10 for small exponents. */
static long long pow10(int exp)
{
    long long r = 1;
    while (exp-- > 0) r *= 10;
    return r;
}

/* Main walk‑forward backtest driver. */
void walk_forward_backtest(const char *snapshot_paths[],
                           size_t snapshot_count,
                           const strategy_t *strategy)
{
    char csv_line[CSV_BUF_LEN];
    size_t i;

    for (i = 0; i + TRAIN_WINDOW < snapshot_count; ++i) {
        /* Load training set. */
        const snapshot_t *train_set[TRAIN_WINDOW];
        size_t j;
        for (j = 0; j < TRAIN_WINDOW; ++j) {
            train_set[j] = load_snapshot(snapshot_paths[i + j]);
            if (!train_set[j]) {
                /* Skip this window on load failure. */
                goto next_window;
            }
        }
        /* Train the strategy. */
        strategy->train(train_set, TRAIN_WINDOW);

        /* Load test snapshot (the one immediately after training). */
        const snapshot_t *test_snap = load_snapshot(snapshot_paths[i + TRAIN_WINDOW]);
        if (!test_snap) {
