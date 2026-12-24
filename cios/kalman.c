#include <math.h>

typedef struct {
    double x;
    double p;
    double q;
    double r;
} KalmanFilter;

void kalman_init(KalmanFilter *kf, double initial_x, double process_noise, double measurement_noise) {
    kf->x = initial_x;
    kf->p = process_noise;
    kf->q = process_noise;
    kf->r = measurement_noise;
}

double kalman_update(KalmanFilter *kf, double measurement) {
    kf->p += kf->q;
    double k = kf->p / (kf->p + kf->r);
    kf->x += k * (measurement - kf->x);
    kf->p *= (1.0 - k);
    return kf->x;
}

double kalman_predict(KalmanFilter *kf) {
    kf->p += kf->q;
    return kf->x;
}

void kalman_reset(KalmanFilter *kf, double new_x) {
    kf->x = new_x;
    kf->p = kf->q;
}

int kalman_is_valid(const KalmanFilter *kf) {
    if (kf == 0) return 0;
    if (isnan(kf->x) || isinf(kf->x)) return 0;
    if (isnan(kf->p) || isinf(kf->p)) return 0;
    if (kf->p < 0.0) return 0;
    if (kf->q < 0.0) return 0;
    if (kf->r <= 0.0) return 0;
    return 1;
}

double kalman_get_state(const KalmanFilter *kf) {
    if (!kalman_is_valid(kf)) return 0.0;
    return kf->x;
}

double kalman_get_variance(const KalmanFilter *kf) {
    if (!kalman_is_valid(kf)) return 0.0;
    return kf->p;
}

void kalman_set_process_noise(KalmanFilter *kf, double q) {
    if (q >= 0.0) kf->q = q;
}

void kalman_set_measurement_noise(KalmanFilter *kf, double r) {
    if (r > 0.0) kf->r = r;
}

double kalman_gain(const KalmanFilter *kf) {
    if (!kalman_is_valid(kf)) return 0.0;
    return kf->p / (kf->p + kf->r);
}
