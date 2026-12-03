#include <stdio.h>
#include <stdlib.h>
#include <math.h>

// Function to calculate Pearson correlation coefficient
double pearson_correlation(double *x, double *y, int n) {
    double sum_x = 0.0, sum_y = 0.0, sum_xy = 0.0, sum_x2 = 0.0, sum_y2 = 0.0;
    for (int i = 0; i < n; ++i) {
        sum_x += x[i];
        sum_y += y[i];
        sum_xy += x[i] * y[i];
        sum_x2 += x[i] * x[i];
        sum_y2 += y[i] * y[i];
    }
    double numerator = n * sum_xy - sum_x * sum_y;
    double denominator = sqrt((n * sum_x2 - sum_x * sum_x) * (n * sum_y2 - sum_y * sum_y));
    if (denominator == 0) return 0;
    return numerator / denominator;
}

// Example usage of the Pearson correlation function
void example_usage() {
    double x[] = {1.0, 2.0, 3.0, 4.0, 5.0};
    double y[] = {5.0, 4.0, 3.0, 2.0, 1.0};
    int n = sizeof(x) / sizeof(x[0]);
    double corr = pearson_correlation(x, y, n);
    printf("Pearson Correlation Coefficient: %f\n", corr);
}

int main() {
    example_usage();
    return 0;
}
