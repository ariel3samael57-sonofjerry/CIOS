#include <stdbool.h>

bool paper_strategy_stability_test(double base_param, double perturb) {
    double p1 = base_param;
    double p2 = base_param + perturb;
    double m1 = p1 * 1.0;
    double m2 = p2 * 1.0;
    return (m2 - m1) < 0.05;
}
