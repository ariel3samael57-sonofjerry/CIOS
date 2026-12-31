#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint32_t n;
    int64_t *a;
    int64_t *b;
} Matrix;

bool solve_linear_system(Matrix *m, int64_t *x) {
    if (!m || !m->a || !m->b || !x) return false;
    uint32_t n = m->n;
    if (n == 0) return true;

    for (uint32_t col = 0; col < n; col++) {
        uint32_t pivot = col;
        for (uint32_t row = col + 1; row < n; row++) {
            if (m->a[row * n + col] > m->a[pivot * n + col]) {
                pivot = row;
            }
        }
        if (m->a[pivot * n + col] == 0) return false;

        if (pivot != col) {
            for (uint32_t k = 0; k < n; k++) {
                int64_t tmp = m->a[col * n + k];
                m->a[col * n + k] = m->a[pivot * n + k];
                m->a[pivot * n + k] = tmp;
            }
            int64_t tb = m->b[col];
            m->b[col] = m->b[pivot];
            m->b[pivot] = tb;
        }

        for (uint32_t row = col + 1; row < n; row++) {
            if (m->a[row * n + col] != 0) {
                for (uint32_t k = col; k < n; k++) {
                    m->a[row * n + k] -= m->a[col * n + k] * (m->a[row * n + col] / m->a[col * n + col]);
                }
                m->b[row] -= m->b[col] * (m->a[row * n + col] / m->a[col * n + col]);
            }
        }
    }

    for (uint32_t i = n; i > 0; i--) {
        x[i - 1] = m->b[i - 1] / m->a[(i - 1) * n + (i - 1)];
    }
    return true;
}
