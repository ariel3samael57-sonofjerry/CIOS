#include <stdint.h>
#include <math.h>

typedef enum {
    HMM_STATE_BULL = 0,
    HMM_STATE_BEAR = 1,
    HMM_STATE_SIDEWAYS = 2,
    HMM_STATE_COUNT = 3
} hmm_state_t;

typedef struct {
    double pi[HMM_STATE_COUNT];
    double a[HMM_STATE_COUNT][HMM_STATE_COUNT];
    double mu[HMM_STATE_COUNT];
    double sigma[HMM_STATE_COUNT];
} hmm_model_t;

typedef struct {
    double alpha[HMM_STATE_COUNT];
    double scale;
} hmm_alpha_t;

static double hmm_gaussian_pdf(double x, double mu, double sigma) {
    if (sigma <= 0.0) return 0.0;
    double z = (x - mu) / sigma;
    return exp(-0.5 * z * z) / (sigma * sqrt(2.0 * M_PI));
}

static void hmm_init_model(hmm_model_t *m) {
    m->pi[HMM_STATE_BULL] = 0.3;
    m->pi[HMM_STATE_BEAR] = 0.3;
    m->pi[HMM_STATE_SIDEWAYS] = 0.4;

    m->a[HMM_STATE_BULL][HMM_STATE_BULL] = 0.9;
    m->a[HMM_STATE_BULL][HMM_STATE_BEAR] = 0.05;
    m->a[HMM_STATE_BULL][HMM_STATE_SIDEWAYS] = 0.05;

    m->a[HMM_STATE_BEAR][HMM_STATE_BULL] = 0.05;
    m->a[HMM_STATE_BEAR][HMM_STATE_BEAR] = 0.9;
    m->a[HMM_STATE_BEAR][HMM_STATE_SIDEWAYS] = 0.05;

    m->a[HMM_STATE_SIDEWAYS][HMM_STATE_BULL] = 0.1;
    m->a[HMM_STATE_SIDEWAYS][HMM_STATE_BEAR] = 0.1;
    m->a[HMM_STATE_SIDEWAYS][HMM_STATE_SIDEWAYS] = 0.8;

    m->mu[HMM_STATE_BULL] = 0.001;
    m->mu[HMM_STATE_BEAR] = -0.001;
    m->mu[HMM_STATE_SIDEWAYS] = 0.0;

    m->sigma[HMM_STATE_BULL] = 0.01;
    m->sigma[HMM_STATE_BEAR] = 0.015;
    m->sigma[HMM_STATE_SIDEWAYS] = 0.005;
}

static void hmm_forward_init(const hmm_model_t *m, double obs, hmm_alpha_t *alpha) {
    alpha->scale = 0.0;
    for (int i = 0; i < HMM_STATE_COUNT; i++) {
        alpha->alpha[i] = m->pi[i] * hmm_gaussian_pdf(obs, m->mu[i], m->sigma[i]);
        alpha->scale += alpha->alpha[i];
    }
    if (alpha->scale > 0.0) {
        for (int i = 0; i < HMM_STATE_COUNT; i++) {
            alpha->alpha[i] /= alpha->scale;
        }
    }
}

static void hmm_forward_step(const hmm_model_t *m, double obs, hmm_alpha_t *alpha) {
    double next_alpha[HMM_STATE_COUNT];
    double next_scale = 0.0;

    for (int j = 0; j < HMM_STATE_COUNT; j++) {
        double sum = 0.0;
        for (int i = 0; i < HMM_STATE_COUNT; i++) {
            sum += alpha->alpha[i] * m->a[i][j];
        }
        next_alpha[j] = sum * hmm_gaussian_pdf(obs, m->mu[j], m->sigma[j]);
        next_scale += next_alpha[j];
    }

    if (next_scale > 0.0) {
        for (int j = 0; j < HMM_STATE_COUNT; j++) {
            alpha->alpha[j] = next_alpha[j] / next_scale;
        }
    } else {
        for (int j = 0; j < HMM_STATE_COUNT; j++) {
            alpha->alpha[j] = 1.0 / HMM_STATE_COUNT;
        }
    }
}

hmm_state_t hmm_detect_regime(const double *returns, int n) {
    if (n <= 0) return HMM_STATE_SIDEWAYS;

    hmm_model_t model;
    hmm_init_model(&model);

    hmm_alpha_t alpha;
    hmm_forward_init(&model, returns[0], &alpha);

    for (int t = 1; t < n; t++) {
        hmm_forward_step(&model, returns[t], &alpha);
    }

    int best_state = HMM_STATE_SIDEWAYS;
    double max_prob = -1.0;
    for (int i = 0; i < HMM_STATE_COUNT; i++) {
        if (alpha.alpha[i] > max_prob) {
            max_prob = alpha.alpha[i];
            best_state = i;
        }
    }

    return (hmm_state_t)best_state;
}

int hmm_test_regime_detection(void) {
    double bull_returns[10] = {0.01, 0.02, 0.015, 0.01, 0.02, 0.01, 0.015, 0.02, 0.01, 0.015};
    double bear_returns[10] = {-0.01, -0.02, -0.015, -0.01, -0.02, -0.01, -0.015, -0.02, -0.01, -0.015};
    double sideways_returns[10] = {0.001, -0.001, 0.002, -0.002, 0.001, -0.001, 0.002, -0.002, 0.001, -0.001};

    if (hmm_detect_regime(bull_returns, 10) != HMM_STATE_BULL) return 1;
    if (hmm_detect_regime(bear_returns, 10) != HMM_STATE_BEAR) return 1;
    if (hmm_detect_regime(sideways_returns, 10) != HMM_STATE_SIDEWAYS) return 1;

    return 0;
}
