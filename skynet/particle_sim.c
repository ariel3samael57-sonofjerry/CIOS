#include <stdint.h>

typedef struct { float x, y, z; } vec3;
typedef struct { vec3 p, v; } particle;

static inline vec3 vadd(vec3 a, vec3 b) { return (vec3){a.x+b.x, a.y+b.y, a.z+b.z}; }
static inline vec3 vscale(vec3 a, float s) { return (vec3){a.x*s, a.y*s, a.z*s}; }

void sim_step(particle *ps, uint32_t n, float dt) {
    vec3 g = {0.0f, 0.0f, -9.81f};
    for (uint32_t i = 0; i < n; i++) {
        ps[i].v = vadd(ps[i].v, vscale(g, dt));
        ps[i].p = vadd(ps[i].p, vscale(ps[i].v, dt));
    }
}
