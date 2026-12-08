#include <assert.h>
#include "skynet/matrix.h"

static void test_mat_mul_units(void) {
    mat_t a = mat_new(2, 2, UNIT_M);
    mat_t b = mat_new(2, 2, UNIT_S);
    mat_t c = mat_mul(a, b);
    assert(c.unit == UNIT_M_S);
    mat_free(a); mat_free(b); mat_free(c);
}

int main(void) {
    test_mat_mul_units();
    return 0;
}
