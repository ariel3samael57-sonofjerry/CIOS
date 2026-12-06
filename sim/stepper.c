/* CIOS simulation stepper - basic physics numerics */
#include <stdint.h>
#include <stddef.h>

typedef struct {
    double x, y, z;
} vec3_t;

typedef struct {
    vec3_t pos;
    vec3_t vel;
    vec3_t acc;
    double mass;
} body_t;

typedef struct {
    body_t *bodies;
    size_t count;
    double dt;
} sim_t;

static inline vec3_t vec3_add(vec3_t a, vec3_t b)
{
    return (vec3_t){a.x + b.x, a.y + b.y, a.z + b.z};
}

static inline vec3_t vec3_scale(vec3_t a, double s)
{
    return (vec3_t){a.x * s, a.y * s, a.z * s};
}

static inline vec3_t vec3_sub(vec3_t a, vec3_t b)
{
    return (vec3_t){a.x - b.x, a.y - b.y, a.z - b.z};
}

static inline double vec3_len(vec3_t a)
{
    return __builtin_sqrt(a.x*a.x + a.y*a.y + a.z*a.z);
}

static inline vec3_t vec3_norm(vec3_t a)
{
    double len = vec3_len(a);
    if (len == 0.0) return (vec3_t){0,0,0};
    return vec3_scale(a, 1.0 / len);
}

void sim_step(sim_t *sim)
{
    const double G = 6.67430e-11;
    const double softening = 1e-3;

    for (size_t i = 0; i < sim->count; i++) {
        vec3_t acc = {0, 0, 0};
        for (size_t j = 0; j < sim->count; j++) {
            if (i == j) continue;
            vec3_t r = vec3_sub(sim->bodies[j].pos, sim->bodies[i].pos);
            double dist2 = r.x*r.x + r.y*r.y + r.z*r.z + softening*softening;
            double dist = __builtin_sqrt(dist2);
            double force = G * sim->bodies[i].mass * sim->bodies[j].mass / dist2;
            vec3_t dir = vec3_scale(r, 1.0 / dist);
            acc = vec3_add(acc, vec3_scale(dir, force / sim->bodies[i].mass));
        }
        sim->bodies[i].acc = acc;
    }

    for (size_t i = 0; i < sim->count; i++) {
        sim->bodies[i].vel = vec3_add(sim->bodies[i].vel,
                                      vec3_scale(sim->bodies[i].acc, sim->dt));
        sim->bodies[i].pos = vec3_add(sim->bodies[i].pos,
                                      vec3_scale(sim->bodies[i].vel, sim->dt));
    }
}

void sim_init(sim_t *sim, body_t *bodies, size_t count, double dt)
{
    sim->bodies = bodies;
    sim->count = count;
    sim->dt = dt;
}

int sim_energy(const sim_t *sim, double *kinetic, double *potential)
{
    if (!sim || !kinetic || !potential) return -1;
    *kinetic = 0.0;
    *potential = 0.0;
    const double G = 6.67430e-11;

    for (size_t i = 0; i < sim->count; i++) {
        double v2 = sim->bodies[i].vel.x * sim->bodies[i].vel.x +
                    sim->bodies[i].vel.y * sim->bodies[i].vel.y +
                    sim->bodies[i].vel.z * sim->bodies[i].vel.z;
        *kinetic += 0.5 * sim->bodies[i].mass * v2;

        for (size_t j = i + 1; j < sim->count; j++) {
            vec3_t r = vec3_sub(sim->bodies[j].pos, sim->bodies[i].pos);
            double dist = vec3_len(r);
            if (dist > 0.0) {
                *potential -= G * sim->bodies[i].mass * sim->bodies[j].mass / dist;
            }
        }
    }
    return 0;
}
