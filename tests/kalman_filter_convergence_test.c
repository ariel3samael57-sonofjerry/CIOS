#include <stdio.h>
#include <stdlib.h>
#include "cios-model.h"

void test_kalman_filter_convergence() {
    // Initialize synthetic volatility data
    double *data = malloc(100 * sizeof(double));
    for (int i = 0; i < 100; i++) {
        data[i] = rand() % 100;
    }

    // Initialize Kalman filter parameters
    double initial_estimate = 0.0;
    double process_variance = 1.0;
    double measurement_variance = 1.0;

    // Create Kalman filter instance
    KalmanFilter kf = createKalmanFilter(initial_estimate, process_variance, measurement_variance);

    // Apply filter to data
    for (int i = 0; i < 100; i++) {
        kf.predict();
        kf.update(data[i]);
    }

    // Check convergence properties
    if (kf.stateEstimate > 90 || kf.stateEstimate < 10) {
        printf("Test failed: Filter did not converge.\n");
    } else {
        printf("Test passed: Filter converged.\n");
    }

    free(data);
}

int main() {
    test_kalman_filter_convergence();
    return 0;
}
