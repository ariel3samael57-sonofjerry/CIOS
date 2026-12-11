#include "matrix.h"
#include <assert.h>

static void test_matmul_identity(void) {
    mat_t a = mat_identity(3);
    mat_t b = mat_rand(3, 3);
    mat_t c = mat_mul(a, b);
    assert(mat_eq(c, b));
    mat_free(a); mat_free(b); mat_free(c);
}

int main(void) {
    test_matmul_identity();
    return 0;
}
