#include <stdint.h>
#include <math.h>

typedef struct {
    double mu;
    double omega;
    double alpha;
    double beta;
    double sigma2;
} GarchState;

static double box_muller(uint64_t *state) {
    *state = *state * 6364136223846793005ULL + 1442695040888963407ULL;
    double u1 = (double)(*state >> 11) / 9007199254740992.0;
    if (u1 < 1e-15) u1 = 1e-15;
    *state = *state * 6364136223846793005ULL + 1442695040888963407ULL;
    double u2 = (double)(*state >> 11) / 9007199254740992.0;
    return sqrt(-2.0 * log(u1)) * cos(2.0 * M_PI * u2);
}

void garch_step(GarchState *s, uint64_t *rng) {
    double z = box_muller(rng);
    double eps = sqrt(s->sigma2) * z;
    s->sigma2 = s->omega + s->alpha * eps * eps + s->beta * s->sigma2;
    s->mu += eps;
}

void synth_stress_init(GarchState *s, double mu, double omega, double alpha, double beta, double sigma2) {
    s->mu = mu;
    s->omega = omega;
    s->alpha = alpha;
    s->beta = beta;
    s->sigma2 = sigma2;
}

void synth_stress_generate(GarchState *s, uint64_t *rng, double *out, size_t n) {
    for (size_t i = 0; i < n; i++) {
        garch_step(s, rng);
        out[i] = s->mu;
    }
}

int synth_stress_validate(const GarchState *s) {
    if (s->omega < 0.0 || s->alpha < 0.0 || s->beta < 0.0) return 0;
    if (s->alpha + s->beta >= 1.0) return 0;
    if (s->sigma2 <= 0.0) return 0;
    return 1;
}
