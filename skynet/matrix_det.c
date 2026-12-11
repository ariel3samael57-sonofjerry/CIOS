#include <stddef.h>

static int is_square(size_t rows, size_t cols) {
    return rows == cols && rows > 0;
}

double matrix_det(const double *m, size_t n, int *err) {
    if (!m || !err || !is_square(n, n)) {
        if (err) *err = -1;
        return 0.0;
    }
    *err = 0;
    if (n == 1) return m[0];
    if (n == 2) return m[0]*m[3] - m[1]*m[2];
    double d = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double sub[(n-1)*(n-1)];
        for (size_t r = 1; r < n; ++r) {
            for (size_t c = 0, k = 0; c < n; ++c) {
                if (c == i) continue;
                sub[(r-1)*(n-1) + k++] = m[r*n + c];
            }
        }
        int sub_err = 0;
        double sign = (i % 2 == 0) ? 1.0 : -1.0;
        d += sign * m[i] * matrix_det(sub, n-1, &sub_err);
        if (sub_err) { *err = sub_err; return 0.0; }
    }
    return d;
}
