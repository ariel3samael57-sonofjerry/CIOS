#include <math.h>

typedef struct {
    double slope;
    double intercept;
} linreg_t;

linreg_t linreg_slope(const double *y, int n) {
    double sum_x = 0.0, sum_y = 0.0, sum_xy = 0.0, sum_xx = 0.0;
    for (int i = 0; i < n; i++) {
        double x = (double)i;
        sum_x += x;
        sum_y += y[i];
        sum_xy += x * y[i];
        sum_xx += x * x;
    }
    double denom = (double)n * sum_xx - sum_x * sum_x;
    if (denom == 0.0) {
        return (linreg_t){0.0, 0.0};
    }
    double slope = ((double)n * sum_xy - sum_x * sum_y) / denom;
    double intercept = (sum_y - slope * sum_x) / (double)n;
    return (linreg_t){slope, intercept};
}

double trend_channel(const double *prices, int n, int lookback) {
    if (n < lookback || lookback < 2) return 0.0;
    const double *window = prices + (n - lookback);
    linreg_t lr = linreg_slope(window, lookback);
    return lr.slope * (double)lookback + lr.intercept;
}
