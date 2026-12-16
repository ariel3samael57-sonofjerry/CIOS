#include "skynet/fixed.h"
#include <assert.h>

static void test_exp_q1616(void) {
    fixed_t one = fixed_from_int(1);
    fixed_t zero = fixed_from_int(0);
    assert(fixed_exp(zero) == one);
    assert(fixed_exp(one) > one);
}

int main(void) {
    test_exp_q1616();
    return 0;
}
