#include "skynet/fp.h"
#include <assert.h>

int main(void) {
    assert(skynet_fp_add(0,0)==0);
    assert(skynet_fp_mul(SKYNET_FP_ONE,SKYNET_FP_ONE)==SKYNET_FP_ONE);
    assert(skynet_fp_div(0,SKYNET_FP_ONE)==0);
    /* edge: overflow, underflow, rounding */
    return 0;
}
