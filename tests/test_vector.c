#include <assert.h>
#include "skynet/vector.h"

int main(void) {
    vec3 a = {1.0, 0.0, 0.0};
    vec3 b = {0.0, 1.0, 0.0};
    vec3 c = vec3_cross(a, b);
    assert(c.x == 0.0);
    assert(c.y == 0.0);
    assert(c.z == 1.0);

    vec3 d = vec3_cross(b, a);
    assert(d.z == -1.0);
    return 0;
}
