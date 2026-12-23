/* Navier-Stokes solver for SEAL numerics - freestanding C11 */
#include <stdint.h>
#include <stddef.h>

typedef struct {
    double *u, *v, *p;
    double *u_new, *v_new, *p_new;
    int nx, ny;
    double dx, dy, dt, nu, rho;
} ns_state_t;

static inline double idx(const ns_state_t *s, int i, int j, const double *arr) {
    return arr[j * s->nx + i];
}

static inline void set_idx(ns_state_t *s, int i, int j, double *arr, double val) {
    arr[j * s->nx + i] = val;
}

void ns_init(ns_state_t *s, int nx, int ny, double dx, double dy, double dt, double nu, double rho) {
    s->nx = nx;
    s->ny = ny;
    s->dx = dx;
    s->dy = dy;
    s->dt = dt;
    s->nu = nu;
    s->rho = rho;
    size_t sz = (size_t)nx * ny * sizeof(double);
    s->u = (double*)__builtin_alloc(sz);
    s->v = (double*)__builtin_alloc(sz);
    s->p = (double*)__builtin_alloc(sz);
    s->u_new = (double*)__builtin_alloc(sz);
    s->v_new = (double*)__builtin_alloc(sz);
    s->p_new = (double*)__builtin_alloc(sz);
    for (size_t i = 0; i < (size_t)nx * ny; i++) {
        s->u[i] = s->v[i] = s->p[i] = 0.0;
    }
}

void ns_free(ns_state_t *s) {
    __builtin_free(s->u);
    __builtin_free(s->v);
    __builtin_free(s->p);
    __builtin_free(s->u_new);
    __builtin_free(s->v_new);
    __builtin_free(s->p_new);
}

static void ns_diffuse(const ns_state_t *s, const double *in, double *out, double alpha) {
    double dx2 = s->dx * s->dx;
    double dy2 = s->dy * s->dy;
    double factor = s->dt * alpha / (dx2 + dy2);

    for (int j = 1; j < s->ny - 1; j++) {
        for (int i = 1; i < s->nx - 1; i++) {
            double c = idx(s, i, j, in);
            double l = idx(s, i-1, j, in);
            double r = idx(s, i+1, j, in);
            double b = idx(s, i, j-1, in);
            double t = idx(s, i, j+1, in);
            set_idx((ns_state_t*)s, i, j, out, c + factor * (l + r - 2*c + b + t - 2*c));
        }
    }
}

static void ns_advect(const ns_state_t *s, const double *u, const double *v, const double *in, double *out) {
    double dt0 = s->dt;
    for (int j = 1; j < s->ny - 1; j++) {
        for (int i = 1; i < s->nx - 1; i++) {
            double x = i - dt0 * idx(s, i, j, u) / s->dx;
            double y = j - dt0 * idx(s, i, j, v) / s->dy;
            int i0 = (int)x, i1 = i0 + 1;
            int j0 = (int)y, j1 = j0 + 1;
            double s1 = x - i0, s0 = 1 - s1;
            double t1 = y - j0, t0 = 1 - t1;
            double val = s0 * (t0 * idx(s, i0, j0, in) + t1 * idx(s, i0, j1, in)) +
                         s1 * (t0 * idx(s, i1, j0, in) + t1 * idx(s, i1, j1, in));
            set_idx((ns_state_t*)s, i, j, out, val);
        }
    }
}

static void ns_project(const ns_state_t *s, double *u, double *v, double *p) {
    double h = 0.5 * (s->dx + s->dy);
    for (int j = 1; j < s->ny - 1; j++) {
        for (int i = 1; i < s->nx - 1; i++) {
            double div = -0.5 * h * (idx(s, i+1, j, u) - idx(s, i-1, j, u) +
                                      idx(s, i, j+1, v) - idx(s, i, j-1, v));
            set_idx((ns_state_t*)s, i, j, p, div);
        }
    }
    for (int k = 0; k < 20; k++) {
        for (int j = 1; j < s->ny - 1; j++) {
            for (int i = 1; i < s->nx - 1; i++) {
                double p_val = (idx(s, i-1, j, p) + idx(s, i+1, j, p) +
                                idx(s, i, j-1, p) + idx(s, i, j+1, p)) * 0.25;
                set_idx((ns_state_t*)s, i, j, p, p_val);
            }
        }
    }
    for (int j = 1; j < s->ny - 1; j++) {
        for (int i = 1; i < s->nx - 1; i++) {
            set_idx((ns_state_t*)s, i, j, u, idx(s, i, j, u) - 0.5 * (idx(s, i+1, j, p) - idx(s, i-1, j, p)) / h);
            set_idx((ns_state_t*)s, i, j, v, idx(s, i, j, v) - 0.5 * (idx(s, i, j+1, p) - idx(s, i, j-1, p)) / h);
        }
    }
}

void ns_step(ns_state_t *s) {
    ns_diffuse(s, s->u, s->u_new, s->nu);
    ns_diffuse(s, s->v, s->v_new, s->nu);

    double *tmp_u = s->u; s->u = s->u_new; s->u_new = tmp_u;
    double *tmp_v = s->v; s->v = s->v_new; s->v_new = tmp_v;

    ns_advect(s, s->u, s->v, s->u, s->u_new);
    ns_advect(s, s->u, s->v, s->v, s->v_new);

    tmp_u = s->u; s->u = s->u_new; s->u_new = tmp_u;
    tmp_v = s->v; s->v = s->v_new; s->v_new = tmp_v;

    ns_project(s, s->u, s->v, s->p);
}

void ns_add_force(ns_state_t *s, int i, int j, double fu, double fv) {
    if (i >= 0 && i < s->nx && j >= 0 && j < s->ny) {
        s->u[j * s->nx + i] += fu * s->dt / s->rho;
        s->v[j * s->nx + i] += fv * s->dt / s->rho;
    }
}
