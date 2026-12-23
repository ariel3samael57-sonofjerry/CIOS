#include "arima.h"

int arima_forecast(const double *data, size_t n, size_t steps, double *out)
{
    if (!data || !out || n < 2) {
        return -1;
    }

    /* Estimate AR(1) coefficient phi using ordinary least squares:
       phi = Σ(y_t * y_{t-1}) / Σ(y_{t-1}^2) for t = 1 .. n-1 */
    double num = 0.0;
    double den = 0.0;
    for (size_t i = 1; i < n; ++i) {
        double y_prev = data[i - 1];
        double y_curr = data[i];
        num += y_curr * y_prev;
        den += y_prev * y_prev;
    }

    if (den == 0.0) {
        /* All previous values are zero; forecast zeros */
        for (size_t i = 0; i < steps; ++i) {
            out[i] = 0.0;
        }
        return 0;
    }

    double phi = num / den;

    /* Generate forecasts recursively */
    double last = data[n - 1];
    for (size_t i = 0; i < steps; ++i) {
        double forecast = phi * last;
        out[i] = forecast;
        last = forecast;
    }

    return 0;
}
