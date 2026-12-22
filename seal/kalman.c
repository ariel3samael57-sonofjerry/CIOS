#include <math.h>

typedef struct {
    double x;
    double P;
} KalmanState;

typedef struct {
    double Q;
    double R;
} KalmanParams;

KalmanState kalman_init(double x0, double P0) {
    KalmanState s;
    s.x = x0;
    s.P = P0;
    return s;
}

KalmanState kalman_predict(KalmanState s, KalmanParams p) {
    s.P += p.Q;
    return s;
}

KalmanState kalman_update(KalmanState s, KalmanParams p, double z) {
    double S = s.P + p.R;
    double K = s.P / S;
    s.x += K * (z - s.x);
    s.P = (1.0 - K) * s.P;
    return s;
}

int kalman_test(void) {
    KalmanParams p = {0.1, 1.0};
    KalmanState s = kalman_init(0.0, 1.0);
    
    double z1 = 1.0;
    s = kalman_predict(s, p);
    s = kalman_update(s, p, z1);
    
    if (s.x < 0.5 || s.x > 1.5) return 1;
    if (s.P >= 1.0) return 1;
    
    double z2 = 1.0;
    s = kalman_predict(s, p);
    s = kalman_update(s, p, z2);
    
    return 0;
}
