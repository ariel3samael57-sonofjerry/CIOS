#include <math.h>
double equity_smoothness_penalty(double *curve, int n) {
    if (n < 2) return 0.0;
    double sum = 0.0;
    for (int i = 1; i < n; i++) {
        double d = curve[i] - curve[i-1];
        sum += d * d;
    }
    return sum / (n - 1);
}
double paper_fitness(double profit, double max_dd) {
    double base = profit;
    double penalty = 0.5 * max_dd;
    return base - penalty;
}
