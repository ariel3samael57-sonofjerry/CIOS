/*
 * Kalman Filter implementation for dynamic volatility estimation
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>

typedef struct {
    double x; // State variable
    double P; // Estimate error covariance
    double F; // State transition matrix
    double H; // Measurement function
    double Q; // Process noise covariance
    double R; // Measurement noise covariance
} KalmanFilter;

KalmanFilter* kalman_filter_init(double initial_x, double initial_P) {
    KalmanFilter* kf = malloc(sizeof(KalmanFilter));
    kf->x = initial_x;
    kf->P = initial_P;
    kf->F = 1.0;
    kf->H = 1.0;
    kf->Q = 0.01;
    kf->R = 0.1;
    return kf;
}

void kalman_filter_update(KalmanFilter* kf, double z) {
    // Prediction update
    kf->x = kf->F * kf->x;
    kf->P = kf->F * kf->P * kf->F + kf->Q;

    // Measurement update
    double y = z - kf->H * kf->x;
    double S = kf->H * kf->P * kf->H + kf->R;
    double K = kf->P * kf->H / S;
    kf->x += K * y;
    kf->P = (1 - K * kf->H) * kf->P;
}

double kalman_filter_get_state(KalmanFilter* kf) {
    return kf->x;
}

void kalman_filter_free(KalmanFilter* kf) {
    free(kf);
}
