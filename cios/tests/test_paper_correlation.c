/* Job #2570: unit tests for paper krakenbot position correlation and the
 * simulated correlation risk limit. Deterministic, offline. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

#include "../risk/paper_correlation.h"

static int failures = 0;
#define CHECK(cond) do { if (!(cond)) { printf("FAIL %s:%d %s\n", __FILE__, __LINE__, #cond); failures++; } } while (0)
#define NEAR(a, b, tol) CHECK(fabs((a) - (b)) <= (tol))

/* returns[t * n + a] */
static void test_perfect_and_inverse(void) {
    enum { N = 3, T = 6 };
    double r[T * N], c[N * N];
    const double base[T] = {0.01, -0.02, 0.015, 0.003, -0.007, 0.02};
    for (int t = 0; t < T; t++) {
        r[t * N + 0] = base[t];
        r[t * N + 1] = 2.5 * base[t] + 0.001; /* positive affine -> +1 */
        r[t * N + 2] = -base[t];               /* mirror -> -1 */
    }
    CHECK(cios_compute_correlation(r, N, T, c) == 0);
    for (int i = 0; i < N; i++) NEAR(c[i * N + i], 1.0, 1e-12);
    NEAR(c[0 * N + 1], 1.0, 1e-12);
    NEAR(c[0 * N + 2], -1.0, 1e-12);
    NEAR(c[1 * N + 2], -1.0, 1e-12);
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++) CHECK(c[i * N + j] == c[j * N + i]);
}

static void test_known_value(void) {
    /* x = 1..5, y = {2, 4, 5, 4, 5}: Pearson r = 0.7745966692414834 */
    enum { N = 2, T = 5 };
    const double x[T] = {1, 2, 3, 4, 5}, y[T] = {2, 4, 5, 4, 5};
    double r[T * N], c[N * N];
    for (int t = 0; t < T; t++) { r[t * N] = x[t]; r[t * N + 1] = y[t]; }
    CHECK(cios_compute_correlation(r, N, T, c) == 0);
    NEAR(c[1], 0.7745966692414834, 1e-12);
}

static void test_orthogonal_and_constant(void) {
    enum { N = 3, T = 4 };
    /* col0 and col1 are orthogonal after centering; col2 is constant */
    const double a[T] = {1, -1, 1, -1}, b[T] = {1, 1, -1, -1};
    double r[T * N], c[N * N];
    for (int t = 0; t < T; t++) { r[t * N] = a[t]; r[t * N + 1] = b[t]; r[t * N + 2] = 0.004; }
    CHECK(cios_compute_correlation(r, N, T, c) == 0);
    NEAR(c[0 * N + 1], 0.0, 1e-12);
    CHECK(c[0 * N + 2] == 0.0);
    CHECK(c[2 * N + 2] == 0.0); /* zero variance reports 0, never NaN */
    for (int i = 0; i < N * N; i++) CHECK(!isnan(c[i]));
}

static void test_bounds_on_pseudorandom_data(void) {
    enum { N = 5, T = 200 };
    double r[T * N], c[N * N];
    unsigned s = 12345u;
    for (int i = 0; i < T * N; i++) {
        s = s * 1103515245u + 12345u;
        r[i] = ((double)(s >> 8) / 16777216.0 - 0.5) * 0.04;
    }
    CHECK(cios_compute_correlation(r, N, T, c) == 0);
    for (int i = 0; i < N * N; i++) CHECK(c[i] >= -1.0 - 1e-12 && c[i] <= 1.0 + 1e-12);
    for (int i = 0; i < N; i++)
        for (int j = i + 1; j < N; j++) CHECK(fabs(c[i * N + j]) < 0.3);
}

static void test_bad_arguments(void) {
    double r[4] = {0.1, 0.2, 0.3, 0.4}, c[4];
    CHECK(cios_compute_correlation(NULL, 2, 2, c) == -1);
    CHECK(cios_compute_correlation(r, 2, 2, NULL) == -1);
    CHECK(cios_compute_correlation(r, 0, 2, c) == -1);
    CHECK(cios_compute_correlation(r, 2, 0, c) == -1);
    CHECK(cios_compute_correlation(r, 2, 1, c) == -1); /* one period: undefined */
}

static void test_risk_limit(void) {
    enum { N = 3 };
    const double c[N * N] = {
        1.0, 0.55, -0.92,
        0.55, 1.0, 0.10,
        -0.92, 0.10, 1.0,
    };
    size_t i = 99, j = 99;
    CHECK(cios_correlation_limit_breached(c, N, 0.80, &i, &j) == 1);
    CHECK(i == 0 && j == 2); /* worst |corr| pair, negative counts too */
    CHECK(cios_correlation_limit_breached(c, N, 0.95, &i, &j) == 0);
    CHECK(cios_correlation_limit_breached(c, N, 0.92, NULL, NULL) == 0); /* strict > */
    CHECK(cios_correlation_limit_breached(c, 1, 0.5, NULL, NULL) == 0);  /* diagonal ignored */
    CHECK(cios_correlation_limit_breached(NULL, N, 0.8, NULL, NULL) == -1);
    CHECK(cios_correlation_limit_breached(c, N, -0.1, NULL, NULL) == -1);
    CHECK(cios_correlation_limit_breached(c, N, NAN, NULL, NULL) == -1);
}

int main(void) {
    test_perfect_and_inverse();
    test_known_value();
    test_orthogonal_and_constant();
    test_bounds_on_pseudorandom_data();
    test_bad_arguments();
    test_risk_limit();
    if (failures) {
        printf("paper correlation: %d failure(s)\n", failures);
        return 1;
    }
    printf("paper correlation: ok\n");
    return 0;
}
