#include <stdint.h>
double paper_fitness_atr_percent(double atr, double close) {
    if (close <= 0.0) return 0.0;
    return (atr / close) * 100.0;
}
