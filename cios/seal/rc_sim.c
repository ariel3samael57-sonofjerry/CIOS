#include <stdint.h>
#include <math.h>

typedef struct {
    double R;
    double C;
    double V0;
    double Vt;
} rc_params_t;

typedef struct {
    double t;
    double v;
} rc_sample_t;

int rc_simulate(const rc_params_t *p, rc_sample_t *out, int n) {
    if (!p || !out || n <= 0) return -1;
    if (p->R <= 0.0 || p->C <= 0.0) return -1;

    double tau = p->R * p->C;
    double dt = (n > 1) ? (p->Vt / (double)(n - 1)) : 0.0;

    for (int i = 0; i < n; i++) {
        double t = i * dt;
        double v = p->V0 + (p->Vt - p->V0) * (1.0 - exp(-t / tau));
        out[i].t = t;
        out[i].v = v;
    }
    return 0;
}

double rc_time_constant(const rc_params_t *p) {
    if (!p || p->R <= 0.0 || p->C <= 0.0) return -1.0;
    return p->R * p->C;
}

double rc_voltage_at(const rc_params_t *p, double t) {
    if (!p || p->R <= 0.0 || p->C <= 0.0 || t < 0.0) return -1.0;
    double tau = p->R * p->C;
    return p->V0 + (p->Vt - p->V0) * (1.0 - exp(-t / tau));
}
