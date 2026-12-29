#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    int r, c;
    double *d;
} Mat;

static int mat_mul(const Mat *a, const Mat *b, Mat *out) {
    if (a->c != b->r) return -1;
    out->r = a->r; out->c = b->c;
    out->d = calloc((size_t)out->r * out->c, sizeof(double));
    if (!out->d) return -1;
    for (int i = 0; i < out->r; i++)
        for (int j = 0; j < out->c; j++) {
            double s = 0.0;
            for (int k = 0; k < a->c; k++) s += a->d[i * a->c + k] * b->d[k * b->c + j];
            out->d[i * out->c + j] = s;
        }
    return 0;
}

static int mat_pow(const Mat *m, int n, Mat *out) {
    if (n < 0) return -1;
    Mat res = {m->r, m->c, calloc((size_t)m->r * m->c, sizeof(double))};
    for (int i = 0; i < m->r; i++) res.d[i * m->c + i] = 1.0;
    Mat base = *m;
    while (n > 0) {
        if (n & 1) { Mat tmp; if (mat_mul(&res, &base, &tmp)) return -1; free(res.d); res = tmp; }
        n >>= 1;
        if (n) { Mat tmp; if (mat_mul(&base, &base, &tmp)) return -1; free(base.d); base = tmp; }
    }
    *out = res;
    return 0;
}

int main(void) {
    Mat m = {2, 2, (double[]){2, 1, 1, 2}};
    Mat r;
    if (mat_pow(&m, 3, &r)) return 1;
    double exp[] = {11, 14, 14, 11};
    for (int i = 0; i < 4; i++) if (r.d[i] != exp[i]) return 1;
    free(r.d);
    return 0;
}
