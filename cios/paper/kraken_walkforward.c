#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

#define WINDOW 20
#define STEP 5

typedef struct {
    double mu;
    double sigma;
} Stats;

Stats compute_stats(const double *data, int n) {
    Stats s = {0.0, 0.0};
    if (n <= 0) return s;
    double sum = 0.0;
    for (int i = 0; i < n; i++) sum += data[i];
    s.mu = sum / n;
    double var = 0.0;
    for (int i = 0; i < n; i++) {
        double d = data[i] - s.mu;
        var += d * d;
    }
    s.sigma = sqrt(var / n);
    return s;
}

double predict_next(const double *data, int n) {
    if (n < WINDOW) return 0.0;
    Stats s = compute_stats(data + (n - WINDOW), WINDOW);
    double last = data[n - 1];
    if (s.sigma < 1e-9) return s.mu;
    double z = (last - s.mu) / s.sigma;
    return s.mu - 0.5 * z * s.sigma;
}

int run_walkforward(const double *prices, int total_len) {
    if (total_len < WINDOW + STEP) return 0;
    int successes = 0;
    int total = 0;
    for (int i = WINDOW; i < total_len; i += STEP) {
        double pred = predict_next(prices, i);
        double actual = prices[i];
        double diff = actual - pred;
        if (fabs(diff) < 1.0) {
            successes++;
        }
        total++;
    }
    if (total == 0) return 0;
    return (successes * 100) / total;
}

void generate_synthetic_mean_reversion(double *data, int n, double mu, double sigma, int seed) {
    srand(seed);
    double x = mu;
    for (int i = 0; i < n; i++) {
        double noise = (rand() / (double)RAND_MAX - 0.5) * 2.0 * sigma;
        x = mu + 0.8 * (x - mu) + noise;
        data[i] = x;
    }
}

int main(void) {
    int n = 1000;
    double *data = (double *)malloc(n * sizeof(double));
    if (!data) return 1;
    
    generate_synthetic_mean_reversion(data, n, 100.0, 2.0, 42);
    
    int acc = run_walkforward(data, n);
    
    if (acc < 50) {
        fprintf(stderr, "FAIL: Accuracy %d%% < 50%%\n", acc);
        free(data);
        return 1;
    }
    
    printf("PASS: Accuracy %d%%\n", acc);
    free(data);
    return 0;
}
