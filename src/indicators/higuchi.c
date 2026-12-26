/* higuchi.c - Higuchi Fractal Dimension indicator
 *
 * Computes the Higuchi fractal dimension of a price series.
 * Freestanding C11 implementation, no libc dependencies.
 *
 * The function returns the estimated fractal dimension.
 * If the input is insufficient, 0.0 is returned.
 */

#include <stddef.h>

/* Compute the Higuchi fractal dimension.
 * x    : pointer to price series (length N)
 * N    : number of samples in x
 * kmax : maximum interval (must be >= 1)
 * Returns fractal dimension as double.
 */
double higuchi_fd(const double *x, size_t N, int kmax)
{
    if (!x || N < 2 || kmax < 1)
        return 0.0;

    if ((size_t)kmax > N / 2)
        kmax = (int)(N / 2);

    double logk[256];
    double logL[256];
    int actual_k = 0;

    for (int k = 1; k <= kmax; ++k) {
        double Lk_sum = 0.0;
        for (int m = 0; m < k; ++m) {
            size_t max_i = (N - m - 1) / k;
            if (max_i == 0)
                continue;
            double Lmk = 0.0;
            for (size_t i = 1; i <= max_i; ++i) {
                size_t idx1 = m + i * k;
                size_t idx0 = m + (i - 1) * k;
                double diff = x[idx1] - x[idx0];
                if (diff < 0.0)
                    diff = -diff;
                Lmk += diff;
            }
            Lmk = (Lmk * (N - 1)) / (max_i * k);
            Lk_sum += Lmk;
        }
        double Lk = Lk_sum / k;
        if (Lk <= 0.0)
            continue;
        logk[actual_k] = -((double)k);
        logL[actual_k] = Lk;
        ++actual_k;
    }

    if (actual_k < 2)
        return 0.0;

    /* Transform to logarithmic scale */
    for (int i = 0; i < actual_k; ++i) {
        /* natural log */
        double xval = logk[i];
        double yval = logL[i];
        /* simple log via change of base using builtin log */
        /* Since we have no libc, approximate log via iterative method:
         * Use binary exponentiation: log(x) ≈ ln2 * log2(x)
         * and log2 via builtin __builtin_clz? Not available.
         * For freestanding, we rely on compiler intrinsic __builtin_log for double.
         */
        logk[i] = __builtin_log(xval);
        logL[i] = __builtin_log(yval);
    }

    /* Linear regression to find slope */
    double sum_x = 0.0, sum_y = 0.0, sum_xy = 0.0, sum_x2 = 0.0;
    for (int i = 0; i < actual_k; ++i) {
        double xi = logk[i];
        double yi = logL[i];
        sum_x += xi;
        sum_y += yi;
        sum_xy += xi * yi;
        sum_x2 += xi * xi;
    }
    double denom = actual_k * sum_x2 - sum_x * sum_x;
    if (denom == 0.0)
        return 0.0;
    double slope = (actual_k * sum_xy - sum_x * sum_y) / denom;
    return slope;
}
 
/* End of higuchi.c */
