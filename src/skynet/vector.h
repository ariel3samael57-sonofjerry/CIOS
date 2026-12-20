#ifndef VECTOR_H
#define VECTOR_H

typedef struct {
    double x, y, z;
} vec3_t;

static inline vec3_t vec3_cross(const vec3_t a, const vec3_t b) {
    vec3_t r;
    r.x = a.y * b.z - a.z * b.y;
    r.y = a.z * b.x - a.x * b.z;
    r.z = a.x * b.y - a.y * b.x;
    return r;
}

#endif // VECTOR_H
