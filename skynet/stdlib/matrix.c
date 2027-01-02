#include <stdint.h>
#include <stddef.h>

typedef struct {
    size_t rows;
    size_t cols;
    double *data;
} Matrix;

int matrix_det(const Matrix *m, double *out) {
    if (!m || !out) return -1;
    if (m->rows != m->cols) return -1;
    if (m->rows == 0) { *out = 1.0; return 0; }

    size_t n = m->rows;
    double **a = (double **)calloc(n, sizeof(double *));
    if (!a) return -1;
    for (size_t i = 0; i < n; i++) {
        a[i] = (double *)malloc(n * sizeof(double));
        if (!a[i]) {
            for (size_t j = 0; j < i; j++) free(a[j]);
            free(a);
            return -1;
        }
        for (size_t j = 0; j < n; j++) a[i][j] = m->data[i * n + j];
    }

    double det = 1.0;
    for (size_t i = 0; i < n; i++) {
        size_t pivot = i;
        for (size_t r = i + 1; r < n; r++) {
            if (a[r][i] > a[pivot][i]) pivot = r;
        }
        if (a[pivot][i] == 0.0) {
            for (size_t j = 0; j < n; j++) free(a[j]);
            free(a);
            return -1;
        }
        if (pivot != i) {
            double *tmp = a[i]; a[i] = a[pivot]; a[pivot] = tmp;
            det = -det;
        }
        det *= a[i][i];
        for (size_t r = i + 1; r < n; r++) {
            double factor = a[r][i] / a[i][i];
            for (size_t c = i; c < n; c++) a[r][c] -= factor * a[i][c];
        }
    }
    for (size_t i = 0; i < n; i++) free(a[i]);
    free(a);
    *out = det;
    return 0;
}
#include <stdint.h>

typedef struct { float m[4][4]; } mat4;

void mat4_mul(mat4 *r, const mat4 *a, const mat4 *b) {
    for (int i = 0; i < 4; i++)
        for (int j = 0; j < 4; j++) {
            r->m[i][j] = 0.0f;
            for (int k = 0; k < 4; k++)
                r->m[i][j] += a->m[i][k] * b->m[k][j];
        }
}
