// Rolling beta calculation for pair-trading (paper only)
// Computes beta of y relative to x over a moving window.
// Parameters:
//   x - pointer to independent asset returns array
//   y - pointer to dependent asset returns array
//   n - length of the arrays (must be >= window)
//   window - size of the rolling window (>=1)
//   out - pointer to output array of length n; values before window-1 are set to 0.0
//
// This implementation is freestanding C11, no external dependencies.
//
void rolling_beta(const double *x, const double *y, size_t n, size_t window, double *out) {
    if (window == 0 || n < window) {
        // insufficient data; set all to 0
        for (size_t i = 0; i < n; ++i) out[i] = 0.0;
        return;
    }
    // Initialize sums for first window
    double sum_x = 0.0, sum_y = 0.0, sum_xx = 0.0, sum_xy = 0.0;
    for (size_t i = 0; i < window; ++i) {
        double xi = x[i];
        double yi = y[i];
        sum_x += xi;
        sum_y += yi;
        sum_xx += xi * xi;
        sum_xy += xi * yi;
    }
    // Compute beta for first window ending at index window-1
    double mean_x = sum_x / (double)window;
    double mean_y = sum_y / (double)window;
    double var_x = sum_xx - (sum_x * sum_x) / (double)window;
    double cov_xy = sum_xy - (sum_x * sum_y) / (double)window;
    out[window - 1] = (var_x != 0.0) ? (cov_xy / var_x) : 0.0;
    // Set earlier outputs to 0
    for (size_t i = 0; i < window - 1; ++i) out[i] = 0.0;
    // Slide window
    for (size_t i = window; i < n; ++i) {
        // remove oldest, add newest
        double x_old
