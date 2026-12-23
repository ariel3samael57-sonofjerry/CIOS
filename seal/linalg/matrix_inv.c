#include <seal/linalg.h>
#include <seal/err.h>
#include <string.h>

int seal_mat_inv_f64(seal_mat_f64 *restrict out, const seal_mat_f64 *restrict a)
{
    if (!out || !a) return SEAL_EINVAL;
    if (a->rows != a->cols) return SEAL_EINVAL;
    if (out->rows != a->rows || out->cols != a->cols) return SEAL_EINVAL;

    const size_t n = a->rows;
    double *aug = seal_alloc(n * 2 * n * sizeof(double));
    if (!aug) return SEAL_ENOMEM;

    for (size_t i = 0; i < n; i++) {
        for (size_t j = 0; j < n; j++) {
            aug[i * (2*n) + j] = a->data[i * n + j];
            aug[i * (2*n) + n + j] = (i == j) ? 1.0 : 0.0;
        }
    }

    for (size_t col = 0; col < n; col++) {
        size_t pivot = col;
        double max_val = aug[col * (2*n) + col];
        if (max_val < 0) max_val = -max_val;

        for (size_t row = col + 1; row < n; row++) {
            double val = aug[row * (2*n) + col];
            if (val < 0) val = -val;
            if (val > max_val) {
                max_val = val;
                pivot = row;
            }
        }

        if (max_val < 1e-15) {
            seal_free(aug);
            return SEAL_ESINGULAR;
        }

        if (pivot != col) {
            for (size_t j = 0; j < 2*n; j++) {
                double tmp = aug[col * (2*n) + j];
                aug[col * (2*n) + j] = aug[pivot * (2*n) + j];
                aug[pivot * (2*n) + j] = tmp;
            }
        }

        double piv_val = aug[col * (2*n) + col];
        for (size_t j = 0; j < 2*n; j++) {
            aug[col * (2*n) + j] /= piv_val;
        }

        for (size_t row = 0; row < n; row++) {
            if (row == col) continue;
            double factor = aug[row * (2*n) + col];
            if (factor == 0.0) continue;
            for (size_t j = 0; j < 2*n; j++) {
                aug[row * (2*n) + j] -= factor * aug[col * (2*n) + j];
            }
        }
    }

    for (size_t i = 0; i < n; i++) {
        for (size_t j = 0; j < n; j++) {
            out->data[i * n + j] = aug[i * (2*n) + n + j];
        }
    }

    seal_free(aug);
    return SEAL_OK;
}
