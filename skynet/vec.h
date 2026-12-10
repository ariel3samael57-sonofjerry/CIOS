#ifndef SKYNET_VEC_H
#define SKYNET_VEC_H

typedef struct { float x, y, z; } vec3;

static inline float vec_norm(vec3 v) {
    return __builtin_sqrtf(v.x*v.x + v.y*v.y + v.z*v.z);
}

static inline vec3 vec_cross(vec3 a, vec3 b) {
    return (vec3){a.y*b.z - a.z*b.y, a.z*b.x - a.x*b.z, a.x*b.y - a.y*b.x};
}

#endif
