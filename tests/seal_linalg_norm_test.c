/* Job #2665: linalg norm test harness for seal/linalg.c (SEAL types). */
#include <math.h>
#include <stdio.h>

#include "../seal/linalg.h"

static int fails;
static void near(double got, double want, const char *what) {
    if (fabs(got - want) > 1e-12 * (1.0 + fabs(want))) {
        fprintf(stderr, "FAIL %s: got %.17g want %.17g\n", what, got, want);
        fails++;
    }
}

int main(void) {
    const double v345[2] = {3.0, 4.0};
    const double z[3] = {0.0, 0.0, 0.0};
    const double neg[3] = {-1.0, -2.0, 2.0};
    const double a[3] = {1.0, 2.0, 3.0}, b[3] = {4.0, -5.0, 6.0};

    /* raw-array API */
    near(seal_norm(v345, 2), 5.0, "norm 3-4-5");
    near(seal_norm(z, 3), 0.0, "norm zero vector");
    near(seal_norm(neg, 3), 3.0, "norm with negatives");
    near(seal_norm(v345, 0), 0.0, "norm n=0");
    near(seal_norm(NULL, 3), 0.0, "norm NULL");
    near(seal_dot(a, b, 3), 12.0, "dot");
    near(seal_dot(a, a, 3), seal_norm(a, 3) * seal_norm(a, 3), "dot(a,a)=|a|^2");

    /* sized-vector API */
    seal_vec u = seal_vec_new(3), w = seal_vec_new(3), s = seal_vec_new(2);
    if (!u.data || !w.data || !s.data) { fputs("alloc failed\n", stderr); return 1; }
    for (int i = 0; i < 3; i++) { u.data[i] = a[i]; w.data[i] = b[i]; }
    near(seal_vec_dot(&u, &w), 12.0, "vec dot");
    near(seal_vec_dot(&u, &s), 0.0, "vec dot length mismatch");
    near(seal_vec_norm(&u), sqrt(14.0), "vec norm");
    near(seal_vec_norm(&s), 0.0, "vec norm of zeroed (calloc) vector");
    /* homogeneity |k*u| = |k||u| and triangle inequality |u+w| <= |u|+|w| */
    seal_vec t = seal_vec_new(3);
    if (!t.data) { fputs("alloc failed\n", stderr); return 1; }
    for (int i = 0; i < 3; i++) t.data[i] = -2.5 * u.data[i];
    near(seal_vec_norm(&t), 2.5 * seal_vec_norm(&u), "homogeneity");
    for (int i = 0; i < 3; i++) t.data[i] = u.data[i] + w.data[i];
    if (seal_vec_norm(&t) > seal_vec_norm(&u) + seal_vec_norm(&w) + 1e-12) {
        fputs("FAIL triangle inequality\n", stderr);
        fails++;
    }
    seal_vec empty = seal_vec_new(0);
    near(seal_vec_norm(&empty), 0.0, "empty vec norm");
    near(seal_vec_norm(NULL), 0.0, "NULL vec norm");

    seal_mat m = seal_mat_new(2, 3), bad = seal_mat_new(0, 3);
    if (!m.data || m.rows != 2 || m.cols != 3) { fputs("FAIL mat_new 2x3\n", stderr); fails++; }
    if (bad.data || bad.rows || bad.cols) { fputs("FAIL mat_new 0x3\n", stderr); fails++; }

    seal_vec_free(&u); seal_vec_free(&w); seal_vec_free(&s); seal_vec_free(&t);
    seal_vec_free(&empty); seal_mat_free(&m); seal_mat_free(&bad);
    if (u.data || u.len || m.data || m.rows) { fputs("FAIL free did not reset\n", stderr); fails++; }

    if (fails) { fprintf(stderr, "%d failure(s)\n", fails); return 1; }
    puts("seal linalg norm: ok");
    return 0;
}
