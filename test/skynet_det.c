#include "skynet/linalg.h"
#include <assert.h>

int main(void) {
    float m[4] = {1,2,3,4};
    float d = skynet_mat_det(m, 2);
    assert(d == -2.0f);
    return 0;
}
