#include "fitness.h"

/* paper evolve: turnover penalty term */
double fitness_turnover_penalty(double turnover) {
    return -0.05 * turnover;
}
