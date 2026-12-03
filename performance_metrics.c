#include <stdio.h>

double calculate_calmar_ratio(double sharpe_ratio, double sortino_ratio) {
    return sharpe_ratio / sortino_ratio;
}

void print_calmar_ratio(double sharpe_ratio, double sortino_ratio) {
    double calmar_ratio = calculate_calmar_ratio(sharpe_ratio, sortino_ratio);
    printf("Calmar Ratio: %.4f\n", calmar_ratio);
}
