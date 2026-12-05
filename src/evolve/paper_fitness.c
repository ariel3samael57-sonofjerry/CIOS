#include <stdint.h>

double paper_fitness(double base, double mdd) {
    if (mdd < 0.0) mdd = 0.0;
    if (mdd > 1.0) mdd = 1.0;
    return base * (1.0 - mdd);
}
