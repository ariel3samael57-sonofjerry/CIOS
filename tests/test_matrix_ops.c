#include "skynet/numerics/matrix.h"
#include "test.h"
#include <math.h>

static void test_mat2x2_vec_mul(void) {
    /* Define a 2x2 matrix:
       | 1 2 |
       | 3 4 |
    */
    float mat[4] = {1.0f, 2.0f,
                    3.0f, 4.0f};
    /* Define a vector [5, 6] */
    float vec[2] = {5.0f, 6.0f};
    /* Expected result: [1*5+2*6, 3*5+4*6] = [17, 39] */
    float expected[2] = {17.0f, 39.0f};
    float result[2] = {0};

    /* Perform matrix-vector multiplication */
    matrix_mul_vec2(mat, vec, result);

    /* Verify each component within a small epsilon */
    const float eps = 1e-6f;
    ASSERT(fabsf(result[0] - expected[0]) < eps);
    ASSERT(fabsf(result[1] - expected[1]) < eps);
}

int main(void) {
    test_mat2x2_vec_mul();
    return test_summary();
}
