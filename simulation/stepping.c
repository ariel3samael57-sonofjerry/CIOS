#include <math.h>

typedef struct { float x, y, vx, vy, angle, omega; } Body;

void step_rigid_collision(Body *a, Body *b, float dt) {
    float dx = b->x - a->x;
    float dy = b->y - a->y;
    float dist2 = dx*dx + dy*dy;
    if (dist2 < 1.0f && dist2 > 0.0f) {
        float inv = 1.0f / sqrtf(dist2);
        float nx = dx * inv, ny = dy * inv;
        float rvx = b->vx - a->vx, rvy = b->vy - a->vy;
        float vn = rvx*nx + rvy*ny;
        if (vn < 0.0f) {
            a->vx += vn * nx; a->vy += vn * ny;
            b->vx -= vn * nx; b->vy -= vn * ny;
        }
    }
}
