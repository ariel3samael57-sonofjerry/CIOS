#include <stddef.h>

typedef struct { double x, y, z; } vec3;

static vec3 cross(vec3 a, vec3 b) {
    vec3 r = { a.y * b.z - a.z * b.y,
               a.z * b.x - a.x * b.z,
               a.x * b.y - a.y * b.x };
    return r;
}

int main(void) {
    vec3 a = {1, 0, 0};
    vec3 b = {0, 1, 0};
    vec3 c = cross(a, b);
    if (c.x != 0 || c.y != 0 || c.z != 1) return 1;
    return 0;
}
