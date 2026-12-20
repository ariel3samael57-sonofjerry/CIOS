#include <assert.h>
#include "vector.h"

int main(void) {
    vec3_t a = {1.0, 0.0, 0.0};
    vec3_t b = {0.0, 1.0, 0.0};
    vec3_t c = vec3_cross(a, b);
    assert(c.x == 0.0 && c.y == 0.0 && c.z == 1.0);

    vec3_t d = vec3_cross(b, a);
    assert(d.x == 0.0 && d.y == 0.0 && d.z == -1.0);

    return 0;
}
