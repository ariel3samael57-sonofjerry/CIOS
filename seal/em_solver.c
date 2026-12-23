#include <stdint.h>

typedef struct {
    double ex, ey, ez;
    double hx, hy, hz;
} em_field_t;

typedef struct {
    double dt;
    double dx;
    double dy;
    double dz;
    double c;
} em_config_t;

void em_solve_step(const em_field_t *in, em_field_t *out, const em_config_t *cfg) {
    double cdt_dx = cfg->c * cfg->dt / cfg->dx;
    double cdt_dy = cfg->c * cfg->dt / cfg->dy;
    double cdt_dz = cfg->c * cfg->dt / cfg->dz;

    out->ex = in->ex;
    out->ey = in->ey;
    out->ez = in->ez;
    out->hx = in->hx;
    out->hy = in->hy;
    out->hz = in->hz;

    out->ex += cdt_dx * (in->hy - in->hz);
    out->ey += cdt_dy * (in->hz - in->hx);
    out->ez += cdt_dz * (in->hx - in->hy);

    out->hx += cdt_dx * (in->ey - in->ez);
    out->hy += cdt_dy * (in->ez - in->ex);
    out->hz += cdt_dz * (in->ex - in->ey);
}

int em_validate_config(const em_config_t *cfg) {
    if (cfg->dt <= 0.0 || cfg->dx <= 0.0 || cfg->dy <= 0.0 || cfg->dz <= 0.0 || cfg->c <= 0.0) {
        return 1;
    }
    double cfl = cfg->c * cfg->dt;
    double min_dx = cfg->dx < cfg->dy ? (cfg->dx < cfg->dz ? cfg->dx : cfg->dz) : (cfg->dy < cfg->dz ? cfg->dy : cfg->dz);
    if (cfl > min_dx) {
        return 2;
    }
    return 0;
}
