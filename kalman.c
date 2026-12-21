typedef struct {
    double x;
    double P;
} State;

typedef struct {
    double z;
    double R;
} Measurement;

State kf_init(double x0, double P0) {
    State s;
    s.x = x0;
    s.P = P0;
    return s;
}

State kf_predict(State s, double Q) {
    s.P += Q;
    return s;
}

State kf_update(State s, Measurement m) {
    double S = s.P + m.R;
    double K = s.P / S;
    s.x += K * (m.z - s.x);
    s.P = (1.0 - K) * s.P;
    return s;
}

#ifdef CIOS_TEST
#include <assert.h>

int main(void) {
    State s = kf_init(0.0, 1.0);
    
    s = kf_predict(s, 0.1);
    assert(s.P == 1.1);

    Measurement m = {1.0, 0.5};
    s = kf_update(s, m);
    
    double expected_x = 0.0 + (1.1 / 1.6) * (1.0 - 0.0);
    double expected_p = (1.0 - (1.1 / 1.6)) * 1.1;
    
    assert(s.x > expected_x - 1e-9 && s.x < expected_x + 1e-9);
    assert(s.P > expected_p - 1e-9 && s.P < expected_p + 1e-9);

    return 0;
}
#endif
#include <stdint.h>

static double x = 0.0;
static double p = 1.0;

double kalman_update(double z, double q, double r) {
    p += q;
    double k = p / (p + r);
    x += k * (z - x);
    p *= (1.0 - k);
    return x;
}
