#ifndef CIOS_EVOLVE_BUDGET_H
#define CIOS_EVOLVE_BUDGET_H

#include <stdint.h>
#include <stddef.h>

#define EVOLVE_MAX_FAMILIES 32
#define EVOLVE_HASH_LEN 32

typedef struct {
    char name[64];
    uint64_t trial_budget;
    uint64_t trials_used;
    uint64_t holdout_hash[EVOLVE_HASH_LEN / 8];
    uint8_t holdout_frozen;
    double base_pf_bar;
    double base_expectancy_bar;
} evolve_family_t;

typedef struct {
    evolve_family_t families[EVOLVE_MAX_FAMILIES];
    uint32_t family_count;
    uint64_t global_trial_cap;
} evolve_budget_t;

static inline double evolve_adjusted_bar(double base_bar, uint64_t trials_total) {
    if (trials_total == 0) return base_bar;
    double bonferroni = 1.0 + log2((double)trials_total + 1.0);
    return base_bar * bonferroni;
}

int evolve_budget_init(evolve_budget_t *budget, uint64_t global_cap);
int evolve_family_register(evolve_budget_t *budget, const char *name,
                           uint64_t trial_budget, double pf_bar, double expectancy_bar,
                           const uint64_t *holdout_hash);
int evolve_family_consume(evolve_budget_t *budget, uint32_t family_idx, uint64_t trials);
int evolve_family_parked(const evolve_budget_t *budget, uint32_t family_idx);
double evolve_current_pf_bar(const evolve_budget_t *budget, uint32_t family_idx);
double evolve_current_expectancy_bar(const evolve_budget_t *budget, uint32_t family_idx);
int evolve_holdout_verify(const evolve_budget_t *budget, uint32_t family_idx,
                          const uint64_t *current_hash);
void evolve_verdict_fill(const evolve_budget_t *budget, uint32_t family_idx,
                         uint64_t *out_trials_used, double *out_adj_pf_bar,
                         double *out_adj_expectancy_bar);

#endif
