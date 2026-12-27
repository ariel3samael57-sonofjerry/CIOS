#include "ci_test.h"
#include "linalg.h"
#include <math.h>

static void test_matrix_exponentiation(void) {
    /* Fibonacci Q-matrix: [[1,1],[1,0]] */
    double A[4] = {1.0, 1.0,
                   1.0, 0.0};
    double R[4];
    /* Compute A^5, which should be [[8,5],[5,3]] */
    matrix_power(A, R, 2, 5);
    double expected[4] = {8.0, 5.0,
                          5.0, 3.0};
    for (int i = 0; i < 4; ++i) {
        CI_ASSERT(fabs(R[i] - expected[i]) < 1e-9);
    }
}

CI_TEST(matrix_exponentiation, test_matrix_exponentiation);

