#include <stdint.h>
#include <stddef.h>

typedef struct {
    int64_t x, y, z;
} vec3_t;

typedef struct {
    vec3_t pos;
    vec3_t vel;
    vec3_t acc;
    uint64_t mass;
} body_t;

typedef struct {
    body_t *bodies;
    size_t count;
    uint64_t dt_ns;
} physics_world_t;

static inline vec3_t vec3_add(vec3_t a, vec3_t b)
{
    return (vec3_t){a.x + b.x, a.y + b.y, a.z + b.z};
}

static inline vec3_t vec3_mul_scalar(vec3_t v, uint64_t s)
{
    return (vec3_t){v.x * (int64_t)s, v.y * (int64_t)s, v.z * (int64_t)s};
}

static inline vec3_t vec3_div_scalar(vec3_t v, uint64_t s)
{
    return (vec3_t){v.x / (int64_t)s, v.y / (int64_t)s, v.z / (int64_t)s};
}

void physics_step(physics_world_t *world)
{
    if (!world || !world->bodies || world->count == 0)
        return;

    uint64_t dt = world->dt_ns;
    uint64_t dt_sq = dt * dt;

    for (size_t i = 0; i < world->count; i++) {
        body_t *b = &world->bodies[i];

        vec3_t vel_half = vec3_add(b->vel, vec3_mul_scalar(b->acc, dt / 2));
        b->pos = vec3_add(b->pos, vec3_mul_scalar(vel_half, dt));

        vec3_t force = {0, 0, 0};
        for (size_t j = 0; j < world->count; j++) {
            if (i == j) continue;
            body_t *other = &world->bodies[j];

            vec3_t delta = {
                other->pos.x - b->pos.x,
                other->pos.y - b->pos.y,
                other->pos.z - b->pos.z
            };

            int64_t dist_sq = delta.x * delta.x + delta.y * delta.y + delta.z * delta.z;
            if (dist_sq == 0) continue;

            int64_t dist = dist_sq > 0 ? dist_sq : -dist_sq;
            int64_t force_mag = (int64_t)b->mass * (int64_t)other->mass / dist;

            force.x += delta.x * force_mag / dist;
            force.y += delta.y * force_mag / dist;
            force.z += delta.z * force_mag / dist;
        }

        b->acc = vec3_div_scalar(force, b->mass);
        b->vel = vec3_add(vel_half, vec3_mul_scalar(b->acc, dt / 2));
    }
}

void physics_world_init(physics_world_t *world, body_t *bodies, size_t count, uint64_t dt_ns)
{
    if (!world) return;
    world->bodies = bodies;
    world->count = count;
    world->dt_ns = dt_ns;
}

void skynet_physics_step(double *p, double *v, double dt) {
    *p += *v * dt;
    *v -= 9.81 * dt;
}
