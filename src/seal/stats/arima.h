#ifndef SEAL_STATS_ARIMA_H
#define SEAL_STATS_ARIMA_H

#include <stddef.h>

/**
 * Simple ARIMA(1,0,0) forecast.
 *
 * @param data   Input time-series of length @p n.
 * @param n      Number of observations in @p data (must be >= 2).
 * @param steps  Number of future points to forecast.
 * @param out    Output buffer of length @p steps; receives forecasts.
 *
 * @return 0 on success, -1 on invalid arguments.
 */
int arima_forecast(const double *data, size_t n, size_t steps, double *out);

#endif /* SEAL_STATS_ARIMA_H */
