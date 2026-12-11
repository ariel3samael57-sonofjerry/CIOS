#include <stdint.h>

double mc_position_sizing(double vol, uint32_t trials) {
    double sum = 0.0;
    for (uint32_t i = 0; i < trials; i++) {
        double shock = vol * ((i % 5) - 2) * 0.1;
        double pos = 1.0 / (1.0 + shock);
        if (pos < 0.0) pos = 0.0;
        sum += pos;
    }
    return sum / (double)trials;
}
