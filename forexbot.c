#include <stddef.h>

/* Simple candle representation */
typedef struct {
    double high;
    double low;
    double close;
} Candle;

/* Position direction: 1 = long, -1 = short */
typedef struct {
    double entry_price;
    int direction;
} Position;

/* Compute EMA incrementally.  prev_ema is 0 for the first value. */
static double ema_update(double prev_ema, double price, int period)
{
    double k = 2.0 / (period + 1);
    if (prev_ema == 0.0)
        return price;               /* first EMA = first price */
    return price * k + prev_ema * (1.0 - k);
}

/* Compute the latest ATR(period) from an array of candles. */
static double atr_compute(const Candle *candles, size_t len, int period)
{
    if (len == 0 || period <= 0)
        return 0.0;

    double tr_sum = 0.0;
    double prev_close = candles[0].close;
    for (size_t i = 0; i < len; ++i) {
        double high_low = candles[i].high - candles[i].low;
        double high_pc = candles[i].high - prev_close;
        if (high_pc < 0) high_pc = -high_pc;
        double low_pc = candles[i].low - prev_close;
        if (low_pc < 0) low_pc = -low_pc;
        double tr = high_low;
        if (high_pc > tr) tr = high_pc;
        if (low_pc > tr) tr = low_pc;
        tr_sum += tr;
        prev_close = candles[i].close;
    }
    return tr_sum / period;
}

/* Determine whether a position should be closed.
 * Returns 1 if the position must be closed, 0 otherwise.
 * The caller supplies the current EMA20, EMA50 and ATR14 values.
 */
int forexbot_should_close(const Position *pos,
                          const Candle *candle,
                          double ema20,
                          double ema50,
                          double atr14)
{
    /* EMA flip safety net */
    if (pos->direction == 1 && ema20 < ema50)
        return 1;
    if (pos->direction == -1 && ema20 > ema50)
        return 1;

    /* Compute SL and TP
