#include <assert.h>
#include "drawdown.h"

static void test_drawdown_duration_zero(void) {
    assert(drawdown_duration(0, 100, 100) == 0);
}

static void test_drawdown_duration_positive(void) {
    assert(drawdown_duration(5, 90, 100) == 5);
}

int main(void) {
    test_drawdown_duration_zero();
    test_drawdown_duration_positive();
    return 0;
}
