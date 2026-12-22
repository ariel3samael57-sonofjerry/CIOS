#include <stdint.h>
#include <math.h>

typedef struct {
    double slope;
    double intercept;
    int valid;
} LinRegResult;

LinRegResult linreg_slope(const double *y, int n) {
    LinRegResult res = {0.0, 0.0, 0};
    if (n < 2 || y == 0) return res;

    double sum_x = 0.0, sum_y = 0.0, sum_xy = 0.0, sum_xx = 0.0;
    for (int i = 0; i < n; i++) {
        double x = (double)i;
        sum_x += x;
        sum_y += y[i];
        sum_xy += x * y[i];
        sum_xx += x * x;
    }

    double denom = (double)n * sum_xx - sum_x * sum_x;
    if (denom == 0.0) return res;

    res.slope = ((double)n * sum_xy - sum_x * sum_y) / denom;
    res.intercept = (sum_y - res.slope * sum_x) / (double)n;
    res.valid = 1;
    return res;
}

int linreg_test(void) {
    double y1[] = {1.0, 2.0, 3.0, 4.0};
    LinRegResult r1 = linreg_slope(y1, 4);
    if (!r1.valid) return 0;
    if (fabs(r1.slope - 1.0) > 1e-9) return 0;
    if (fabs(r1.intercept - 1.0) > 1e-9) return 0;

    double y2[] = {5.0, 3.0, 1.0};
    LinRegResult r2 = linreg_slope(y2, 3);
    if (!r2.valid) return 0;
    if (fabs(r2.slope - (-2.0)) > 1e-9) return 0;
    if (fabs(r2.intercept - 5.0) > 1e-9) return 0;

    LinRegResult r3 = linreg_slope(0, 0);
    if (r3.valid) return 0;

    return 1;
}
