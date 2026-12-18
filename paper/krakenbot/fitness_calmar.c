#include <stdint.h>

double krakenbot_fitness_calmar(double ret, double mdd) {
    if (mdd <= 0.0) return 0.0;
    return ret / mdd;
}
