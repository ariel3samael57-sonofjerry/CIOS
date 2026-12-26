/* Freestanding stochastic-gradient optimizer for paper-evolve hyperparameters.
 * Operates in fixed-point (Q16.16) across walk-forward windows. No libc, paper-only.
 */

typedef unsigned long size_t;
typedef signed int int32_t;
typedef signed long int64_t;

#define FP_ONE (1 << 16)
#define RATE_MIN (FP_ONE / 100)      /* 0.01 min mutation rate */
#define RATE_MAX (FP_ONE * 9 / 10)   /* 0.90 max mutation rate */
#define WEIGHT_MIN (FP_ONE / 20)     /* 0.05 min fitness weight */
#define WEIGHT_MAX (FP_ONE * 5)      /* 5.00 max fitness weight */

struct evolve_hyperparams {
    int32_t mutation_rate;   /* Q16.16 */
    int32_t fitness_weight;  /* Q16.16 */
};

static inline int32_t clamp_i32(int32_t val, int32_t min_v, int32_t max_v) {
    if (val < min_v) return min_v;
    if (val > max_v) return max_v;
    return val;
}

/* Updates hyperparameters using a stochastic gradient step.
 * grad_mutation: directional derivative of paper loss w.r.t mutation rate (Q16.16)
 * grad_weight: directional derivative of paper loss w.r.t fitness weight (Q16.16)
 * lr: learning rate step size (Q16.16)
 */
void evolve_sgd_step(struct evolve_hyperparams *hp,
                     int32_t grad_mutation,
                     int32_t grad_weight,
                     int32_t lr)
{
    if (!hp || lr <= 0) return;

    /* step = (grad * lr) >> 16 */
    int64_t delta_m = ((int64_t)grad_mutation * (int64_t)lr) >> 16;
    int64_t delta_w = ((int64_t)grad_weight * (int64_t)lr) >> 16;

    /* Gradient descent: param = param - step */
    int32_t next_rate = hp->mutation_rate - (int32_t)delta_m;
    int32_t next_weight = hp->fitness_weight - (int32_t)delta_w;

    hp->mutation_rate = clamp_i32(next_rate, RATE_MIN, RATE_MAX);
    hp->fitness_weight = clamp_i32(next_weight, WEIGHT_MIN, WEIGHT_MAX);
}
