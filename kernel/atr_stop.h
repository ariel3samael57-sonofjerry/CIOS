#ifndef ATR_STOP_H
#define ATR_STOP_H

/* Compute the Average True Range (ATR) over a given period.
 * high, low, close: arrays of length `len` containing price data.
 * period: number of bars to use for the ATR calculation (must be >=1 and <=len).
 * Returns the ATR as a double. If inputs are invalid, returns 0.0.
 */
double atr_compute(const double *high, const double *low, const double *close,
                   unsigned int len, unsigned int period);

/* Update a trailing stop based on ATR.
 * price: current market price.
 * prev_stop: previous stop value (use 0.0 for first call).
 * atr: current ATR value.
 * multiplier: factor applied to ATR (e.g., 3.0).
 * is_long: non-zero for long position, zero for short.
 * Returns the new stop value.
 */
double atr_trailing_stop(double price, double prev_stop, double atr,
                         double multiplier, int is_long);

#endif /* ATR_STOP_H */
