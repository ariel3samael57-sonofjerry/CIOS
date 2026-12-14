#include <math.h>

typedef struct { float w, x, y, z; } quat;

static inline quat quat_mul(quat a, quat b) {
    return (quat){
        a.w*b.w - a.x*b.x - a.y*b.y - a.z*b.z,
        a.w*b.x + a.x*b.w + a.y*b.z - a.z*b.y,
        a.w*b.y - a.x*b.z + a.y*b.w + a.z*b.x,
        a.w*b.z + a.x*b.y - a.y*b.x + a.z*b.w
    };
}

static inline quat quat_rotate(quat q, float x, float y, float z) {
    quat p = {0, x, y, z};
    quat qc = {q.w, -q.x, -q.y, -q.z};
    return quat_mul(quat_mul(q, p), qc);
}

/* test vectors */
static const quat test_q = {0.7071f, 0.0f, 0.7071f, 0.0f};
static const float test_v[3] = {1.0f, 0.0f, 0.0f};
static const float test_exp[3] = {0.0f, 0.0f, 1.0f};
