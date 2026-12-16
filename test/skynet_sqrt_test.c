#include <assert.h>
#include "skynet/fixed.h"

int main(void) {
    assert(skynet_fixed_sqrt(0) == 0);
    assert(skynet_fixed_sqrt(FIXED_ONE) == FIXED_ONE);
    assert(skynet_fixed_sqrt(4 * FIXED_ONE) == 2 * FIXED_ONE);
    assert(skynet_fixed_sqrt(9 * FIXED_ONE) == 3 * FIXED_ONE);
    return 0;
}
