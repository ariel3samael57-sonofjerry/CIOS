#include <stdint.h>
#include <math.h>

typedef struct {
    double re;
    double im;
} cplx;

typedef struct {
    cplx state[2];
} qubit;

void qubit_init_zero(qubit *q) {
    q->state[0].re = 1.0; q->state[0].im = 0.0;
    q->state[1].re = 0.0; q->state[1].im = 0.0;
}

void qubit_hadamard(qubit *q) {
    cplx s0 = q->state[0];
    cplx s1 = q->state[1];
    q->state[0].re = (s0.re + s1.re) * 0.70710678118654752440;
    q->state[0].im = (s0.im + s1.im) * 0.70710678118654752440;
    q->state[1].re = (s0.re - s1.re) * 0.70710678118654752440;
    q->state[1].im = (s0.im - s1.im) * 0.70710678118654752440;
}

void qubit_x(qubit *q) {
    cplx tmp = q->state[0];
    q->state[0] = q->state[1];
    q->state[1] = tmp;
}

double qubit_prob_zero(const qubit *q) {
    return q->state[0].re * q->state[0].re + q->state[0].im * q->state[0].im;
}

double qubit_prob_one(const qubit *q) {
    return q->state[1].re * q->state[1].re + q->state[1].im * q->state[1].im;
}

int qubit_is_normalized(const qubit *q) {
    double sum = qubit_prob_zero(q) + qubit_prob_one(q);
    return fabs(sum - 1.0) < 1e-9;
}

void qubit_evolve_hx(qubit *q) {
    qubit_hadamard(q);
    qubit_x(q);
}
