void quat_rotate(const float q[4], const float v[3], float r[3]) {
#include <stdbool.h>

typedef struct { float w, x, y, z; } quat;

static inline quat quat_mul(quat a, quat b) {
    return (quat){
        a.w*b.w - a.x*b.x - a.y*b.y - a.z*b.z,
        a.w*b.x + a.x*b.w + a.y*b.z - a.z*b.y,
        a.w*b.y - a.x*b.z + a.y*b.w + a.z*b.x,
        a.w*b.z + a.x*b.y - a.y*b.x + a.z*b.w
    };
}

quat quat_from_axis_angle(float x, float y, float z, float angle) {
    float s = __builtin_sinf(angle * 0.5f);
    float c = __builtin_cosf(angle * 0.5f);
    float n = __builtin_sqrtf(x*x + y*y + z*z);
    if (n > 0.0f) { x /= n; y /= n; z /= n; }
    return (quat){c, x*s, y*s, z*s};
}

void quat_rotate_vec3(quat q, float v[3]) {
    quat p = {0.0f, v[0], v[1], v[2]};
    quat qc = {q.w, -q.x, -q.y, -q.z};
    quat r = quat_mul(quat_mul(q, p), qc);
    v[0] = r.x; v[1] = r.y; v[2] = r.z;
}

static bool test_basic(void) {
    quat q = quat_from_axis_angle(0.0f, 0.0f, 1.0f, 1.5707963f);
    float v[3] = {1.0f, 0.0f, 0.0f};
    quat_rotate_vec3(q, v);
    return (v[0]*v[0] + v[1]*v[1] < 0.0001f) && (v[2]*v[2] < 0.0001f);
}

int skynet_quat_self_test(void) { return test_basic() ? 0 : -1; }
    float t[3] = {
        2*(q[1]*v[2]-q[2]*v[1]),
        2*(q[2]*v[0]-q[0]*v[2]),
        2*(q[0]*v[1]-q[1]*v[0])
    };
    r[0] = v[0] + q[3]*t[0] + (q[1]*t[2]-q[2]*t[1]);
    r[1] = v[1] + q[3]*t[1] + (q[2]*t[0]-q[0]*t[2]);
    r[2] = v[2] + q[3]*t[2] + (q[0]*t[1]-q[1]*t[0]);
}
