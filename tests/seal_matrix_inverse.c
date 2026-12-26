#include <stdio.h>
#include <math.h>

typedef struct {
    double a, b, c, d;
} Mat2x2;

int mat2x2_invert(const Mat2x2 *m, Mat2x2 *out) {
    double det = m->a * m->d - m->b * m->c;
    if (fabs(det) < 1e-12) return -1;
    double inv_det = 1.0 / det;
    out->a = m->d * inv_det;
    out->b = -m->b * inv_det;
    out->c = -m->c * inv_det;
    out->d = m->a * inv_det;
    return 0;
}

int main(void) {
    Mat2x2 m = {2.0, 1.0, 1.0, 3.0};
    Mat2x2 inv;
    if (mat2x2_invert(&m, &inv) != 0) {
        fprintf(stderr, "inversion failed\n");
        return 1;
    }
    double expected_a = 0.6, expected_b = -0.2, expected_c = -0.2, expected_d = 0.4;
    if (fabs(inv.a - expected_a) > 1e-9 ||
        fabs(inv.b - expected_b) > 1e-9 ||
        fabs(inv.c - expected_c) > 1e-9 ||
        fabs(inv.d - expected_d) > 1e-9) {
        fprintf(stderr, "values mismatch: %f %f %f %f\n", inv.a, inv.b, inv.c, inv.d);
        return 1;
    }

    Mat2x2 singular = {1.0, 2.0, 2.0, 4.0};
    Mat2x2 inv2;
    if (mat2x2_invert(&singular, &inv2) == 0) {
        fprintf(stderr, "singular matrix should fail\n");
        return 1;
    }

    printf("PASS\n");
    return 0;
}
