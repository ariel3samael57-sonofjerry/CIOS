/* Freestanding C11 - Paper-only Pareto front archive for evolve */
#ifndef CIOS_EVOLVE_PARETO_H
#define CIOS_EVOLVE_PARETO_H

typedef unsigned long cios_size_t;

#define EVOLVE_PARETO_MAX_OBJECTIVES 4
#define EVOLVE_PARETO_CAPACITY 32

struct pareto_point {
    long objectives[EVOLVE_PARETO_MAX_OBJECTIVES];
    unsigned long candidate_id;
};

struct pareto_archive {
    struct pareto_point points[EVOLVE_PARETO_CAPACITY];
    cios_size_t count;
    cios_size_t num_objectives;
};

/* Returns 1 if a strictly dominates b (higher is better), 0 otherwise */
static inline int pareto_dominates(const struct pareto_point *a,
                                   const struct pareto_point *b,
                                   cios_size_t num_objs) {
    int strictly_better = 0;
    for (cios_size_t i = 0; i < num_objs; ++i) {
        if (a->objectives[i] < b->objectives[i])
            return 0;
        if (a->objectives[i] > b->objectives[i])
            strictly_better = 1;
    }
    return strictly_better;
}

/* Updates Pareto archive with candidate. Returns 1 if added, 0 if dominated/rejected */
static inline int pareto_archive_insert(struct pareto_archive *arch,
                                        const struct pareto_point *candidate) {
    if (!arch || !candidate || arch->num_objectives == 0)
        return 0;

    for (cios_size_t i = 0; i < arch->count; ++i) {
        if (pareto_dominates(&arch->points[i], candidate, arch->num_objectives))
            return 0;
    }

    cios_size_t write_idx = 0;
    for (cios_size_t i = 0; i < arch->count; ++i) {
        if (!pareto_dominates(candidate, &arch->points[i], arch->num_objectives)) {
            if (write_idx != i)
                arch->points[write_idx] = arch->points[i];
            write_idx++;
        }
    }
    if (write_idx >= EVOLVE_PARETO_CAPACITY)
        return 0;
    arch->points[write_idx++] = *candidate;
    arch->count = write_idx;
    return 1;
}

#endif /* CIOS_EVOLVE_PARETO_H */
