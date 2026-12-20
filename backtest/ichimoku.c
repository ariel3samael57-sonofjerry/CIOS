/* Ichimoku Cloud signal generator for paper backtests.
 * Freestanding C11, no libc dependencies.
 * Input: array of price candles (high, low, close) and length.
 * Output: int array of signals:
 *   1  – bullish signal
 *  -1  – bearish signal
 *   0  – no clear signal / insufficient data
 *
 * Signal logic (simplified):
 *   Bullish when:
 *     - Close price > max(SpanA, SpanB)   (price above cloud)
 *     - Tenkan-sen > Kijun-sen            (conversion above base)
 *     - Chikou Span (close shifted -26) > close[-26] (lagging above price)
 *   Bearish when the opposite conditions hold.
 */

struct price_t {
    double high;
    double low;
    double close;
};

/* Helper: highest high over [start, end) */
static double highest_high(const struct price_t *p, int start, int end)
{
    double h = p[start].high;
    for (int i = start + 1; i < end; ++i) {
        if (p[i].high > h) h = p[i].high;
    }
    return h;
}

/* Helper: lowest low over [start, end) */
static double lowest_low(const struct price_t *p, int start, int end)
{
    double l = p[start].low;
    for (int i = start + 1; i < end; ++i) {
        if (p[i].low < l) l = p[i].low;
    }
    return l;
}

/* Compute Ichimoku signals.
 * prices: input array
 * len:    number of candles
 * signals: output array of length len
 */
void ichimoku_signals(const struct price_t *prices, int len, int *signals)
{
    const int TENKAN = 9;
    const int KIJUN  = 26;
    const int SENKOU_B = 52;
    const int SHIFT = 26;   /* forward shift for Span A/B */

    for (int i = 0; i < len; ++i) {
        signals[i] = 0;  /* default */
    }

    for (int i = KIJUN + SHIFT; i < len; ++i) {
        /* Tenkan-sen */
        int t_start = i - TENKAN - SHIFT + 1;
        int t_end   = i - SHIFT + 1;
        if (t_start < 0) continue;
        double tenkan_high = highest_high(prices, t_start, t_end);
        double tenkan_low  = lowest_low (prices, t_start, t_end);
        double tenkan = (tenkan_high + tenkan_low) / 2.0;

        /* Kijun-sen */
        int k_start = i - KIJUN - SHIFT + 1;
        int k_end   = i - SHIFT + 1;
        double kijun_high = highest_high(prices, k_start, k_end);
        double kijun_low  = lowest_low (prices, k_start, k_end);
        double kijun = (kijun_high + kijun_low) / 2.0;

        /* Senkou Span A (forward shifted) */
        double span_a = (tenkan + kijun) / 2.0;

        /* Senkou Span B */
        int b_start = i - SENKOU_B - SHIFT + 1;
        int b_end   = i - SHIFT + 1;
        double spanb_high = highest_high(prices, b_start, b_end);
        double spanb_low  = lowest_low (prices, b_start, b_end);
        double span_b = (spanb_high + spanb_low) / 2.0;

        /* Cloud top/bottom at current index (i) */
        double cloud_top  = span_a > span_b ? span_a : span_b;
        double cloud_bot  = span_a > span_b ? span_b : span_a;

        double close = prices[i - SHIFT].close;  /* price aligned with cloud */

        /* Chikou Span (close shifted -26) */
        double chikou = prices[i - SHIFT].close;          /* current close */
        double chikou_ref = prices[i - SHIFT - KIJUN].close
