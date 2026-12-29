/* Freestanding C11 - Paper/testnet adaptive mutation rate tracker */
#ifndef CIOS_EVOLVE_ADAPTIVE_MUTATION_H
#define CIOS_EVOLVE_ADAPTIVE_MUTATION_H

typedef unsigned long long uint64_t;
typedef unsigned int uint32_t;

struct adaptive_mutation_state {
    uint64_t best_fitness;
    uint32_t plateau_count;
    uint32_t window_size;
    uint32_t plateau_threshold;
    uint32_t base_magnitude;
    uint32_t max_magnitude;
    uint32_t current_magnitude;
};

static inline void adaptive_mutation_init(struct adaptive_mutation_state *s,
                                          uint32_t window_size,
                                          uint32_t plateau_threshold,
                                          uint32_t base_mag,
                                          uint32_t max_mag)
{
    s->best_fitness = 0;
    s->plateau_count = 0;
    s->window_size = window_size ? window_size : 1;
    s->plateau_threshold = plateau_threshold ? plateau_threshold : 1;
    s->base_magnitude = base_mag ? base_mag : 1;
    s->max_magnitude = max_mag >= base_mag ? max_mag : base_mag;
    s->current_magnitude = s->base_magnitude;
}

static inline uint32_t adaptive_mutation_update(struct adaptive_mutation_state *s,
                                                uint64_t window_best_fitness)
{
    if (window_best_fitness > s->best_fitness) {
        s->best_fitness = window_best_fitness;
        s->plateau_count = 0;
        s->current_magnitude = s->base_magnitude;
    } else {
        s->plateau_count++;
        if (s->plateau_count >= s->plateau_threshold) {
            uint32_t step = s->plateau_count - s->plateau_threshold + 1;
            uint64_t next_mag = (uint64_t)s->base_magnitude * (1 + step);
            if (next_mag > s->max_magnitude)
                next_mag = s->max_magnitude;
            s->current_magnitude = (uint32_t)next_mag;
        }
    }
    return s->current_magnitude;
}

#endif /* CIOS_EVOLVE_ADAPTIVE_MUTATION_H */
