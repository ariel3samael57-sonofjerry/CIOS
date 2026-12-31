#include <stdint.h>
#include <stddef.h>

typedef struct {
    double slope;
    int valid;
} linreg_result_t;

linreg_result_t linreg_slope(const double *y, size_t n) {
    linreg_result_t res = {0.0, 0};
    if (n < 2 || y == NULL) {
        return res;
    }

    double sum_x = 0.0;
    double sum_y = 0.0;
    double sum_xy = 0.0;
    double sum_xx = 0.0;

    for (size_t i = 0; i < n; i++) {
        double x = (double)i;
        sum_x += x;
        sum_y += y[i];
        sum_xy += x * y[i];
        sum_xx += x * x;
    }

    double denom = (double)n * sum_xx - sum_x * sum_x;
    if (denom == 0.0) {
        return res;
    }

    res.slope = ((double)n * sum_xy - sum_x * sum_y) / denom;
    res.valid = 1;
    return res;
}

/* Test harness for CI */
#ifdef CIOS_TEST
#include <assert.h>
int main(void) {
    double data[] = {1.0, 2.0, 3.0, 4.0, 5.0};
    linreg_result_t r = linreg_slope(data, 5);
    assert(r.valid == 1);
    assert(r.slope > 0.99 && r.slope < 1.01);
    return 0;
}
#endif
