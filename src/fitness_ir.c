#include <stdint.h>

static inline double ir_fitness(double ret, double bench, double te) {
    if (te <= 0.0) return 0.0;
    return (ret - bench) / te;
}
