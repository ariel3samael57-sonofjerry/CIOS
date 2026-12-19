#include <stdint.h>

int cios_det(int n, const double *a, double *out) {
    if (n <= 0 || n > 64 || !a || !out) return -1;
    if (n == 1) { *out = a[0]; return 0; }

    double m[64 * 64];
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            m[i * n + j] = a[i * n + j];

    double det = 1.0;
    for (int i = 0; i < n; i++) {
        int pivot = i;
        double max_val = m[i * n + i];
        if (max_val < 0) max_val = -max_val;

        for (int r = i + 1; r < n; r++) {
            double v = m[r * n + i];
            if (v < 0) v = -v;
            if (v > max_val) {
                max_val = v;
                pivot = r;
            }
        }

        if (max_val == 0.0) { *out = 0.0; return 0; }

        if (pivot != i) {
            for (int j = 0; j < n; j++) {
                double tmp = m[i * n + j];
                m[i * n + j] = m[pivot * n + j];
                m[pivot * n + j] = tmp;
            }
            det = -det;
        }

        det *= m[i * n + i];

        for (int r = i + 1; r < n; r++) {
            double factor = m[r * n + i] / m[i * n + i];
            for (int j = i; j < n; j++) {
                m[r * n + j] -= factor * m[i * n + j];
            }
        }
    }

    *out = det;
    return 0;
}
