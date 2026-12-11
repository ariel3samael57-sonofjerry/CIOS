#include "vecmat.h"

void seal_vec_mat_mul(double *restrict out, const double *restrict v,
                      const double *restrict m, int rows, int cols) {
    for (int i = 0; i < rows; ++i) {
        double s = 0.0;
        for (int j = 0; j < cols; ++j)
            s += v[j] * m[i * cols + j];
        out[i] = s;
    }
}
