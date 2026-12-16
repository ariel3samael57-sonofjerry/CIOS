#include "linalg.h"
#include <assert.h>

int main(void) {
    vec3 a = {1,0,0}, b = {0,1,0}, c;
    cross(&c, &a, &b);
    assert(c.x == 0 && c.y == 0 && c.z == 1);
    return 0;
}
