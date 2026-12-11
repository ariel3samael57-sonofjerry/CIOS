#include <stdint.h>

void skynet_rigid_step(double *pos, double *vel, double acc, double dt) {
    *vel += acc * dt;
    *pos += *vel * dt;
}

int main(void) {
    double p = 0.0, v = 1.0;
    skynet_rigid_step(&p, &v, 0.5, 0.1);
    return (int)p;
}
#include <stdint.h>

typedef struct {
    float pos[3];
    float vel[3];
} rigid_body_t;

void rigid_body_step(rigid_body_t *b, float dt) {
    for (int i = 0; i < 3; i++) {
        b->pos[i] += b->vel[i] * dt;
    }
}
#include <stdint.h>

typedef struct { float x, y, z, w; } quat;
typedef struct { float x, y, z; } vec3;

static inline quat quat_mul(quat a, quat b) {
    return (quat){a.w*b.x + a.x*b.w + a.y*b.z - a.z*b.y,
                  a.w*b.y - a.x*b.z + a.y*b.w + a.z*b.x,
                  a.w*b.z + a.x*b.y - a.y*b.x + a.z*b.w,
                  a.w*b.w - a.x*b.x - a.y*b.y - a.z*b.z};
}

void rigid_step(quat *q, vec3 *w, float dt) {
    quat dq = {w->x*dt*0.5f, w->y*dt*0.5f, w->z*dt*0.5f, 0.0f};
    *q = quat_mul(*q, dq);
    float n = q->x*q->x + q->y*q->y + q->z*q->z + q->w*q->w;
    if (n > 0.0f) { float s = 1.0f / __builtin_sqrtf(n); q->x*=s; q->y*=s; q->z*=s; q->w*=s; }
}
