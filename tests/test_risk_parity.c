#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>

int risk_parity(int n, double *weights) {
    double sum = 0.0;
    for (int i = 0; i < n; ++i) {
        sum += weights[i];
    }
    for (int i = 0; i < n; ++i) {
        weights[i] /= sum;
    }
    return 0;
}

int main() {
    double weights[] = {0.4, 0.3, 0.3};
    int n = sizeof(weights) / sizeof(weights[0]);
    risk_parity(n, weights);
    for (int i = 0; i < n; ++i) {
        printf("Weight %d: %f\n", i, weights[i]);
    }
    return 0;
}

