#include <assert.h>
#include "slippage.h"

static void test_linear(void) {
    assert(slippage_linear(100, 0.01) == 1);
}

static void test_quadratic(void) {
    assert(slippage_quadratic(100, 0.01) == 1);
}

int main(void) {
    test_linear();
    test_quadratic();
    return 0;
}
