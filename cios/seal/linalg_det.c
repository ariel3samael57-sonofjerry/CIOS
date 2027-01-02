#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint32_t rows;
    uint32_t cols;
    double *data;
} Matrix;

static void swap_rows(double *a, double *b) {
    double tmp = *a;
    *a = *b;
    *b = tmp;
}

int matrix_determinant(const Matrix *m, double *out) {
    if (!m || !m->data || !out) return -1;
    if (m->rows != m->cols) return -1;
    if (m->rows == 0) { *out = 1.0; return 0; }

    uint32_t n = m->rows;
    double *a = (double*)m->data;
    double det = 1.0;

    for (uint32_t i = 0; i < n; i++) {
        uint32_t pivot = i;
        for (uint32_t j = i + 1; j < n; j++) {
            if (a[j*n + i] > a[pivot*n + i]) pivot = j;
        }
        if (pivot != i) {
            for (uint32_t k = 0; k < n; k++) {
                swap_rows(&a[i*n + k], &a[pivot*n + k]);
            }
            det = -det;
        }
        if (a[i*n + i] == 0.0) { *out = 0.0; return 0; }
        det *= a[i*n + i];
        for (uint32_t j = i + 1; j < n; j++) {
            double factor = a[j*n + i] / a[i*n + i];
            for (uint32_t k = i; k < n; k++) {
                a[j*n + k] -= factor * a[i*n + k];
            }
        }
    }
    *out = det;
    return 0;
}
