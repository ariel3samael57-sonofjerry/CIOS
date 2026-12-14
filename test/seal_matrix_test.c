#include "skynet/numerics/matrix.h"
#include <assert.h>

static void test_mul_identity(void) {
    seal_matrix_t a = seal_matrix_identity(3);
    seal_matrix_t b = seal_matrix_mul(a, a);
    assert(seal_matrix_eq(a, b));
}

int main(void) {
    test_mul_identity();
    return 0;
}
