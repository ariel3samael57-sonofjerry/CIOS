#include "linalg.h"
#include <assert.h>

static void test_cross(void) {
    vec3 a = {1,0,0}, b = {0,1,0}, r;
    cross3(&a, &b, &r);
    assert(r.x == 0 && r.y == 0 && r.z == 1);
}

int main(void) {
    test_cross();
    return 0;
}
