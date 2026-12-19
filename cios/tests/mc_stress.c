#include <stdio.h>
#include <stdlib.h>
#include <math.h>

static double rand_double(void) {
    return (double)rand() / (double)RAND_MAX;
}

int main(void) {
    srand(42);
    int n = 1000;
    double mu = 0.0001;
    double sigma = 0.01;
    double initial = 1000.0;
    double min_balance = 1e9;
    double sum = 0.0;

    for (int i = 0; i < n; i++) {
        double bal = initial;
        for (int t = 0; t < 252; t++) {
            double z = sqrt(-2.0 * log(1.0 - rand_double())) * cos(2.0 * M_PI * rand_double());
            double r = mu + sigma * z;
            bal *= (1.0 + r);
        }
        if (bal < min_balance) min_balance = bal;
        sum += bal;
    }

    double mean = sum / n;
    printf("mean=%.4f min=%.4f\n", mean, min_balance);

    if (min_balance <= 0.0) {
        fprintf(stderr, "FAIL: bankruptcy detected\n");
        return 1;
    }
    if (mean < initial * 0.9) {
        fprintf(stderr, "FAIL: mean below threshold\n");
        return 1;
    }

    printf("PASS\n");
    return 0;
}
