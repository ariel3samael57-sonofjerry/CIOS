// R-squared fit metric for krakenbot reports
// Freestanding C11 implementation, no libc dependencies.
// Computes coefficient of determination between observed (y) and predicted (y_pred) data.
// Returns 0.0 if n < 2 or variance of y is zero (to avoid division by zero).
// Parameters:
//   y      - pointer to observed values array
//   y_pred - pointer to predicted values array
//   n      - number of elements in each array
// Returns:
//   R^2 value in [0,1] (or negative if model worse than mean)
double r_squared(const double *y, const double *y_pred, unsigned long n) {
    if (n < 2 || y == 0 || y_pred == 0) {
        return 0.0;
    }
    double sum_y = 0.0;
    for (unsigned long i = 0; i < n; ++i) {
        sum_y += y[i];
    }
    double mean_y = sum_y / (double)n;

    double ss_res = 0.0;
    double ss_tot = 0.0;
    for (unsigned long i = 0; i < n; ++i) {
        double diff = y[i] - y_pred[i];
        ss_res += diff * diff;
        double diff_tot = y[i] - mean_y;
        ss_tot += diff_tot * diff_tot;
    }
    if (ss_tot == 0.0) {
        return 0.0;
    }
    return 1.0 - (ss_res / ss_tot);
}
