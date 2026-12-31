#include "include/cios/evolve_budget.h"
#include <string.h>
#include <math.h>

int evolve_budget_init(evolve_budget_t *budget, uint64_t global_cap) {
    if (!budget) return -1;
    memset(budget, 0, sizeof(*budget));
    budget->global_trial_cap = global_cap;
    return 0;
}

int evolve_family_register(evolve_budget_t *budget, const char *name,
                           uint64_t trial_budget, double pf_bar, double expectancy_bar,
                           const uint64_t *holdout_hash) {
    if (!budget || !name || budget->family_count >= EVOLVE_MAX_FAMILIES) return -1;
    if (trial_budget == 0 || pf_bar <= 0.0 || expectancy_bar <= 0.0) return -1;
    if (!holdout_hash) return -1;

    evolve_family_t *fam = &budget->families[budget->family_count];
    strncpy(fam->name, name, sizeof(fam->name) - 1);
    fam->name[sizeof(fam->name) - 1] = '\0';
    fam->trial_budget = trial_budget;
    fam->trials_used = 0;
    memcpy(fam->holdout_hash, holdout_hash, EVOLVE_HASH_LEN);
    fam->holdout_frozen = 1;
    fam->base_pf_bar = pf_bar;
    fam->base_expectancy_bar = expectancy_bar;

    budget->family_count++;
    return budget->family_count - 1;
}

int evolve_family_consume(evolve_budget_t *budget, uint32_t family_idx, uint64_t trials) {
    if (!budget || family_idx >= budget->family_count) return -1;
    evolve_family_t *fam = &budget->families[family_idx];
    if (fam->trials_used + trials > fam->trial_budget) return -1;
    fam->trials_used += trials;
    return 0;
}

int evolve_family_parked(const evolve_budget_t *budget, uint32_t family_idx) {
    if (!budget || family_idx >= budget->family_count) return -1;
    const evolve_family_t *fam = &budget->families[family_idx];
    return fam->trials_used >= fam->trial_budget;
}

double evolve_current_pf_bar(const evolve_budget_t *budget, uint32_t family_idx) {
    if (!budget || family_idx >= budget->family_count) return 0.0;
    const evolve_family_t *fam = &budget->families[family_idx];
    return evolve_adjusted_bar(fam->base_pf_bar, fam->trials_used);
}

double evolve_current_expectancy_bar(const evolve_budget_t *budget, uint32_t family_idx) {
    if (!budget || family_idx >= budget->family_count) return 0.0;
    const evolve_family_t *fam = &budget->families[family_idx];
    return evolve_adjusted_bar(fam->base_expectancy_bar, fam->trials_used);
}

int evolve_holdout_verify(const evolve_budget_t *budget, uint32_t family_idx,
                          const uint64_t *current_hash) {
    if (!budget || !current_hash || family_idx >= budget->family_count) return -1;
    const evolve_family_t *fam = &budget->families[family_idx];
    if (!fam->holdout_frozen) return -1;
    return memcmp(fam->holdout_hash, current_hash, EVOLVE_HASH_LEN) == 0 ? 0 : -1;
}

void evolve_verdict_fill(const evolve_budget_t *budget, uint32_t family_idx,
                         uint64_t *out_trials_used, double *out_adj_pf_bar,
                         double *out_adj_expectancy_bar) {
    if (!budget || family_idx >= budget->family_count) return;
    const evolve_family_t *fam = &budget->families[family_idx];
    if (out_trials_used) *out_trials_used = fam->trials_used;
    if (out_adj_pf_bar) *out_adj_pf_bar = evolve_current_pf_bar(budget, family_idx);
    if (out_adj_expectancy_bar) *out_adj_expectancy_bar = evolve_current_expectancy_bar(budget, family_idx);
}
