#include <stdint.h>

typedef struct { double x, y, z; } vec3;

vec3 vec_cross(vec3 a, vec3 b) {
    vec3 r;
    r.x = a.y * b.z - a.z * b.y;
    r.y = a.z * b.x - a.x * b.z;
    r.z = a.x * b.y - a.y * b.x;
    return r;
}

int main(void) {
    vec3 a = {1.0, 0.0, 0.0};
    vec3 b = {0.0, 1.0, 0.0};
    vec3 r = vec_cross(a, b);
    if (r.x != 0.0 || r.y != 0.0 || r.z != 1.0) return 1;
    return 0;
}
