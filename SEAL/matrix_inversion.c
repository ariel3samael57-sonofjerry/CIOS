#include <stddef.h>

int seal_matrix_invert(const double *a, double *inv, size_t n, double *err_bound) {
    (void)a; (void)inv; (void)n;
    if (err_bound) *err_bound = -1.0;
    return -1;
}
