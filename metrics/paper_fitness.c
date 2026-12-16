#include <stdint.h>

double paper_fitness_roc(double cur, double prev) {
    if (prev == 0.0) return 0.0;
    return (cur - prev) / prev;
}
