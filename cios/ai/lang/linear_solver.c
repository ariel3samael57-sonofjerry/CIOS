#include <stdint.h>
#include <stddef.h>

typedef struct {
    size_t n;
    double *a;
    double *b;
    double *x;
} LinearSystem;

int cios_linear_solve(LinearSystem *sys) {
    if (!sys || !sys->a || !sys->b || !sys->x || sys->n == 0) return -1;
    
    size_t n = sys->n;
    double *a = sys->a;
    double *b = sys->b;
    double *x = sys->x;

    for (size_t i = 0; i < n; i++) {
        double max_val = 0.0;
        size_t max_row = i;
        for (size_t r = i; r < n; r++) {
            double val = a[r * n + i];
            if (val < 0) val = -val;
            if (val > max_val) {
                max_val = val;
                max_row = r;
            }
        }
        if (max_val == 0.0) return -1;

        if (max_row != i) {
            for (size_t c = i; c < n; c++) {
                double tmp = a[i * n + c];
                a[i * n + c] = a[max_row * n + c];
                a[max_row * n + c] = tmp;
            }
            double tmp_b = b[i];
            b[i] = b[max_row];
            b[max_row] = tmp_b;
        }

        for (size_t r = i + 1; r < n; r++) {
            double factor = a[r * n + i] / a[i * n + i];
            for (size_t c = i; c < n; c++) {
                a[r * n + c] -= factor * a[i * n + c];
            }
            b[r] -= factor * b[i];
        }
    }

    for (size_t i = n; i-- > 0;) {
        double sum = b[i];
        for (size_t j = i + 1; j < n; j++) {
            sum -= a[i * n + j] * x[j];
        }
        x[i] = sum / a[i * n + i];
    }

    return 0;
}
