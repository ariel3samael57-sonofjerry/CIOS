#ifndef ENGRES_QUATERNION_H
#define ENGRES_QUATERNION_H

/* Basic quaternion type for 3D numerics.
 * Components are stored as (w, x, y, z) where w is the scalar part.
 * All operations are defined for float precision.
 */

typedef struct {
    float w;
    float x;
    float y;
    float z;
} quaternion_t;

/* Construct a quaternion from components. */
static inline quaternion_t quaternion_make(float w, float x, float y, float z) {
    quaternion_t q = { w, x, y, z };
    return q;
}

/* Quaternion multiplication: q = a * b */
static inline quaternion_t quaternion_mul(const quaternion_t *a, const quaternion_t *b) {
    quaternion_t r;
    r.w = a->w * b->w - a->x * b->x - a->y * b->y - a->z * b->z;
    r.x = a->w * b->x + a->x * b->w + a->y * b->z - a->z * b->y;
    r.y = a->w * b->y - a->x * b->z + a->y * b->w + a->z * b->x;
    r.z = a->w * b->z + a->x * b->y - a->y * b->x + a->z * b->w;
    return r;
}

/* Compute the squared magnitude of a quaternion. */
static inline float quaternion_norm_sq(const quaternion_t *q) {
    return q->w * q->w + q->x * q->x + q->y * q->y + q->z * q->z;
}

/* Normalize a quaternion in-place. Returns 0 on success, -1 if zero length. */
static inline int quaternion_normalize(quaternion_t *q) {
    float n = quaternion_norm_sq(q);
    if (n <= 0.0f) return -1;
    float inv = 1.0f / __builtin_sqrtf(n);
    q->w *= inv;
    q->x *= inv;
    q->y *= inv;
    q->z *= inv;
    return 0;
}

#endif /* ENGRES_QUATERNION_H */
