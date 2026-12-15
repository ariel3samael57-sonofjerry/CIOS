#include <stdint.h>

typedef struct { float x, y; } vec2;

void step(vec2 *p, vec2 *v, float dt) {
    p->x += v->x * dt;
    p->y += v->y * dt;
    v->y -= 9.81f * dt;
}
