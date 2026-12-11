#include <stdint.h>

typedef struct { float x, y; } vec2;

static inline vec2 vadd(vec2 a, vec2 b) { return (vec2){a.x+b.x, a.y+b.y}; }
static inline vec2 vscale(vec2 a, float s) { return (vec2){a.x*s, a.y*s}; }

void physics_step(vec2 *pos, vec2 *vel, vec2 acc, float dt, uint32_t n) {
    for (uint32_t i = 0; i < n; i++) {
        vel[i] = vadd(vel[i], vscale(acc, dt));
        pos[i] = vadd(pos[i], vscale(vel[i], dt));
    }
}
