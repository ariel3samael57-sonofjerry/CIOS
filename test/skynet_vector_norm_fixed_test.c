#include "skynet.h"
#include <assert.h>

static void test_norm_fixed(void) {
    fixed_t v[3] = {FIXED(1), FIXED(0), FIXED(0)};
    assert(skynet_vec_norm_fixed(v, 3) == FIXED(1));
    fixed_t v2[2] = {FIXED(3), FIXED(4)};
    assert(skynet_vec_norm_fixed(v2, 2) == FIXED(5));
}

int main(void) {
    test_norm_fixed();
    return 0;
}
