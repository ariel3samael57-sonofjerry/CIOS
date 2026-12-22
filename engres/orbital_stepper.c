/* Simple orbital mechanics stepper – paper/testnet only */
/* Freestanding C11, no external dependencies beyond <math.h> */

struct vector3 {
    double x;
    double y;
    double z;
};

struct orbital_state {
    struct vector3 pos;   /* position vector (meters) */
    struct vector3 vel;   /* velocity vector (meters/second) */
    double mu;            /* standard gravitational parameter (m^3/s^2) */
};

/* Compute the Euclidean norm of a vector */
static inline double vec3_norm(const struct vector3 *v)
{
    return __builtin_sqrt(v->x * v->x + v->y * v->y + v->z * v->z);
}

/* Scale a vector by a scalar */
static inline struct vector3 vec3_scale(const struct vector3 *v, double s)
{
    struct vector3 r = { v->x * s, v->y * s, v->z * s };
    return r;
}

/* Add two vectors */
static inline struct vector3 vec3_add(const struct vector3 *a,
                                      const struct vector3 *b)
{
    struct vector3 r = { a->x + b->x, a->y + b->y, a->z + b->z };
    return r;
}

/* Perform a single integration step using simple Euler method */
void orbital_step(struct orbital_state *st, double dt)
{
    double r = vec3_norm(&st->pos);
    if (r == 0.0) return; /* avoid division by zero */

    double factor = -st->mu / (r * r * r);
    struct vector3 accel = { st->pos.x * factor,
                             st->pos.y * factor,
                             st->pos.z * factor };

    /* Update velocity: v = v + a*dt */
    struct vector3 dv = vec3_scale(&accel, dt);
    st->vel = vec3_add(&st->vel, &dv);

    /* Update position: p = p + v*dt */
    struct vector3 dp = vec3_scale(&st->vel, dt);
    st->pos = vec3_add(&st->pos, &dp);
}
