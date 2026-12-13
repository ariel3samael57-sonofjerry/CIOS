#include <stdbool.h>

bool stochastic_crossover_filter(double k, double d, double threshold) {
    if (k > threshold && d <= threshold) return true;
    if (k < threshold && d >= threshold) return false;
    return k > d;
}
