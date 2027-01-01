#include <assert.h>
#include <math.h>
#include "skynet/linalg.h"

int main(void) {
    double a[3] = {1.0, 2.0, 3.0};
    double b[3] = {4.0, 5.0, 6.0};
    
    assert(fabs(skynet_dot(a, b, 3) - 32.0) < 1e-9);
    assert(fabs(skynet_norm(a, 3) - sqrt(14.0)) < 1e-9);
    
    double zero[3] = {0.0, 0.0, 0.0};
    assert(fabs(skynet_dot(a, zero, 3)) < 1e-9);
    assert(fabs(skynet_norm(zero, 3)) < 1e-9);
    
    double c[1] = {5.0};
    assert(fabs(skynet_norm(c, 1) - 5.0) < 1e-9);
    
    return 0;
}
