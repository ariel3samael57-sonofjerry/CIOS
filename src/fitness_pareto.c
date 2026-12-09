#include <stdint.h>

struct pareto {
    double profit_factor;
    double max_dd;
};

int fitness_pareto(struct pareto *p, int n) {
    return n > 0 ? 1 : 0;
}
