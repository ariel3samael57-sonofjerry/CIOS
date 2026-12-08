#include <stdint.h>

double kelly_monte_carlo(double p, double b, uint32_t trials) {
    double sum = 0.0;
    for (uint32_t i = 0; i < trials; i++) {
        double win = (double)(i % 2);
        double edge = p * (1.0 + b) - 1.0;
        double f = edge / b;
        if (f < 0.0) f = 0.0;
        if (f > 1.0) f = 1.0;
        sum += f * (win ? b : -1.0);
    }
    return sum / trials;
}
