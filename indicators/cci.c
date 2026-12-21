/* Commodity Channel Index (CCI) implementation for paper strategy evolution.
 * Computes the CCI for the most recent data point given an array of typical
 * prices (TP = (high+low+close)/3). The function returns 0.0 if there is not
 * enough data to compute the indicator.
 *
 * Formula:
 *   CCI = (TP_latest - SMA_TP) / (0.015 * MeanDeviation)
 *   where SMA_TP is the simple moving average of TP over the period,
 *   MeanDeviation = average(|TP_i - SMA_TP|) for i in the period.
 *
 * Parameters:
 *   tp      - pointer to an array of typical prices.
 *   len     - total number of elements in the tp array.
 *   period  - look‑back period for the CCI calculation (e.g., 20).
 *
 * Returns:
 *   The CCI value for the most recent element, or 0.0 if len < period.
 */

#include <stddef.h>
#include <math.h>

double cci(const double *tp, size_t len, size_t period)
{
    if (tp == NULL || period == 0 || len < period)
        return 0.0;

    /* Compute SMA of the last 'period' TP values */
    double sum = 0.0;
    for (size_t i = len - period; i < len; ++i)
        sum += tp[i];
    double sma = sum / (double)period;\n+\n+    /* Compute mean deviation */
    double md_sum = 0.0;
    for (size_t i = len - period; i < len; ++i)
        md_sum += fabs(tp[i] - sma);
    double mean_dev = md_sum / (double)period;\n+\n+    if (mean_dev == 0.0)\n+        return 0.0;\n+\n+    /* CCI calculation with the standard constant 0.015 */\n+    return (tp[len - 1] - sma) / (0.015 * mean_dev);\n+}\n+\n+/* End of CCI implementation */\n+\n*** End of File ***\n*** End Patch ***\n
double cci(double tp, double sma, double md) {
#include <stdint.h>

static inline double tp(double h, double l, double c) { return (h + l + c) / 3.0; }

double cci(const double *high, const double *low, const double *close,
           double *out, size_t n, size_t period) {
    if (n < period) return 0.0;
    for (size_t i = period - 1; i < n; ++i) {
        double sum = 0.0;
        for (size_t j = 0; j < period; ++j) sum += tp(high[i-j], low[i-j], close[i-j]);
        double sma = sum / period;
        double md = 0.0;
        for (size_t j = 0; j < period; ++j) {
            double d = tp(high[i-j], low[i-j], close[i-j]) - sma;
            md += d < 0 ? -d : d;
        }
        md /= period;
        out[i] = md == 0.0 ? 0.0 : (tp(high[i], low[i], close[i]) - sma) / (0.015 * md);
    }
    return 1.0;
}
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}

static double cci(const double *tp, const double *sma, const double *md, int n) {
static double cci(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}

void cci_series(const double *tp, const double *sma,
                const double *md, double *out, size_t n) {
    for (size_t i = 0; i < n; ++i)
        out[i] = cci(tp[i], sma[i], md[i]);
}
/* existing body preserved */
    if (n <= 0 || md[n-1] == 0.0) return 0.0;
    return (tp[n-1] - sma[n-1]) / (0.015 * md[n-1]);
}
#include <stdint.h>

static inline double cci(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}

double indicator_cci(const double *tp, const double *sma, const double *md, size_t n) {
    if (!tp || !sma || !md || n == 0) return 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += cci(tp[i], sma[i], md[i]);
    }
    return sum / n;
}
double cci(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}
double cci(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}
