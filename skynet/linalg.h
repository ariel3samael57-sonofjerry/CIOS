typedef struct { float x, y, z; } vec3;

static inline vec3 vec3_cross(vec3 a, vec3 b) {
    vec3 r = { a.y*b.z - a.z*b.y, a.z*b.x - a.x*b.z, a.x*b.y - a.y*b.x };
    return r;
}
/* skynet linalg: cross product (3D) */
static inline void skynet_vec3_cross(float *r, const float *a, const float *b) {
    r[0] = a[1]*b[2] - a[2]*b[1];
    r[1] = a[2]*b[0] - a[0]*b[2];
    r[2] = a[0]*b[1] - a[1]*b[0];
}
#ifndef SKYNET_LINALG_H
#define SKYNET_LINALG_H

/* STEM research kit skeleton: linalg required */

void linalg_init(void);

#endif
