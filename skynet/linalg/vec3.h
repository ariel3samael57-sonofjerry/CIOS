/* SPDX-License-Identifier: MIT */
/* vec3.h - 3D vector utilities for Skynet linalg */

#ifndef SKynet_LINALG_VEC3_H
#define SKynet_LINALG_VEC3_H

/* Simple 3D vector type. */
typedef struct {
    double x;
    double y;
    double z;
} vec3_t;

/* Compute the cross product of two vectors.
 * Returns a vector perpendicular to both a and b.
 * The operation follows right-hand rule.
 */
static inline vec3_t vec3_cross(vec3_t a, vec3_t b)
{
    vec3_t r;
    r.x = a.y * b.z - a.z * b.y;
    r.y = a.z * b.x - a.x * b.z;
    r.z = a.x * b.y - a.y * b.x;
    return r;
}

#endif /* SKynet_LINALG_VEC3_H */
