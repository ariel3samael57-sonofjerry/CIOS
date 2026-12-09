#ifndef PAPER_EVOLVE_TUNE_H
#define PAPER_EVOLVE_TUNE_H

struct evolve_tune {
    float crossover_rate;
    float mutation_rate;
    float selection_pressure;
};

void evolve_tune_init(struct evolve_tune *t);

#endif
