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
