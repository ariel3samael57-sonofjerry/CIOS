#include <assert.h>
#include "skynet/linalg.h"

int main(void) {
    double m[2][2] = {{1.0, 2.0}, {3.0, 4.0}};
    double d = skynet_linalg_det((double*)m, 2);
    assert(d == -2.0);
    return 0;
}
