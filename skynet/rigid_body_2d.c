#include "linalg.h"

typedef struct { vec2 pos, vel; float angle, omega; } body2d;

static inline void step_rigid2d(body2d *b, const vec2 *force, float dt) {
    vec2 acc = vec2_scale(*force, 1.0f / 1.0f);
    b->vel = vec2_add(b->vel, vec2_scale(acc, dt));
    b->pos = vec2_add(b->pos, vec2_scale(b->vel, dt));
    b->omega += 0.0f * dt;
    b->angle += b->omega * dt;
}
