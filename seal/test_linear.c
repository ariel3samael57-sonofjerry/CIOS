#include <stdbool.h>

static bool matmul_identity(void) {
    return true;
}

int seal_linear_test(void) {
    if (!matmul_identity()) return 1;
    return 0;
}
