/* Keltner Channel breakout detection – freestanding C11 */
/* No external dependencies; operates on raw price arrays */

/* Compute Exponential Moving Average (EMA) */
static float ema(const float *data, size_t len, size_t period)
{
    if (len < period || period == 0) return 0.0f;
    const float k = 2.0f / ((float)period + 1.0f);
    float ema_val = data[0];
    for (size_t i = 1; i < len; ++i) {
        ema_val = data[i] * k + ema_val * (1.0f - k);
    }
    return ema_val;
}

/* Compute True Range for a single bar */
static float true_range(float high, float low, float prev_close)
{
    float tr1 = high - low;
    float tr2 = high > prev_close ? high - prev_close : prev_close - high;
    float tr3 = low > prev_close ? low - prev_close : prev_close - low;
    float tr = tr1;
    if (tr2 > tr) tr = tr2;
    if (tr3 > tr) tr = tr3;
    return tr;
}

/* Compute Average True Range (ATR) using EMA of True Range */
static float atr(const float *high, const float *low, const float *close,
                 size_t len, size_t period)
{
    if (len <= period || period == 0) return 0.0f;
    /* Allocate temporary buffer for TR values */
    float tr_buf[256]; /* assume period <= 255; adjust as needed */
    size_t tr_len = 0;
    for (size_t i = 1; i < len && tr_len < sizeof(tr_buf)/sizeof(tr_buf[0]); ++i) {
        tr_buf[tr_len++] = true_range(high[i], low[i], close[i-1]);
    }
    return ema(tr_buf, tr_len, period);
}

/* Keltner breakout detection.
 * Returns 1 for upward breakout, -1 for downward breakout, 0 otherwise.
 * out_signal receives the same value for convenience.
 */
int keltner_breakout(const float *high, const float *low, const float *close,
                     size_t len, size_t period, float multiplier,
                     int *out_signal)
{
    if (len < period + 2 || out_signal == 0) return -1;
    /* Compute middle EMA of close prices */
    float middle = ema(close, len, period);
    /* Compute ATR */
    float range = atr(high, low, close, len, period);
    float upper = middle + multiplier * range;
    float lower = middle - multiplier * range;
    float last_price = close[len - 1];
    int signal = 0;
    if (last_price > upper) {
        signal = 1;
    } else if (last_price < lower) {
        signal = -1;
    }
    *out_signal = signal;
    return 0;
}
/* End of keltner.c */
