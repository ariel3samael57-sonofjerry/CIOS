#include <stdint.h>
#include <math.h>

typedef struct {
    double x;
    double y;
    double vx;
    double vy;
} Vec2;

typedef struct {
    Vec2 pos;
    Vec2 vel;
    double mass;
} Body;

void physics_step(Body *b, double dt, double gravity) {
    if (dt <= 0.0) return;

    b->vel.vy -= gravity * dt;

    b->pos.x += b->vel.vx * dt;
    b->pos.y += b->vel.vy * dt;

    if (b->pos.y < 0.0) {
        b->pos.y = 0.0;
        b->vel.vy = -b->vel.vy * 0.8;
        if (fabs(b->vel.vy) < 0.01) {
            b->vel.vy = 0.0;
        }
    }
}

void physics_step_multi(Body *bodies, int count, double dt, double gravity) {
    for (int i = 0; i < count; i++) {
        physics_step(&bodies[i], dt, gravity);
    }
}

double kinetic_energy(const Body *b) {
    return 0.5 * b->mass * (b->vel.vx * b->vel.vx + b->vel.vy * b->vel.vy);
}

double potential_energy(const Body *b, double gravity) {
    return b->mass * gravity * b->pos.y;
}
