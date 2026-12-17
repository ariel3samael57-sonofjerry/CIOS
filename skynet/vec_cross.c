#include <stdint.h>

typedef struct { int32_t x, y, z; } vec3i;

static inline vec3i vec_cross(vec3i a, vec3i b) {
    vec3i r = {
        a.y * b.z - a.z * b.y,
        a.z * b.x - a.x * b.z,
        a.x * b.y - a.y * b.x
    };
    return r;
}
