#include "skynet.h"

int test_norm_l2(void) {
    vec3 v = {3.0f, 4.0f, 0.0f};
    float n = vec_norm_l2(&v);
    return (n > 4.9f && n < 5.1f) ? 0 : 1;
}

int main(void) {
    return test_norm_l2();
}
