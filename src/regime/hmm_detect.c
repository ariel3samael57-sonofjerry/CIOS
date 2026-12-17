#include <stdint.h>

static double forward_step(double obs, double *pi, double (*a)[2], double (*b)[2], int t, double *alpha) {
    if (t == 0) {
        alpha[0] = pi[0] * b[0][(int)obs];
        alpha[1] = pi[1] * b[1][(int)obs];
    } else {
        alpha[0] = (alpha[0]*a[0][0] + alpha[1]*a[1][0]) * b[0][(int)obs];
        alpha[1] = (alpha[0]*a[0][1] + alpha[1]*a[1][1]) * b[1][(int)obs];
    }
    return alpha[0] + alpha[1];
}

int regime_switch_detect(double *obs, int n) {
    double pi[2] = {0.5, 0.5};
    double a[2][2] = {{0.9, 0.1}, {0.1, 0.9}};
    double b[2][2] = {{0.8, 0.2}, {0.2, 0.8}};
    double alpha[2] = {0};
    for (int t = 0; t < n; t++) forward_step(obs[t], pi, a, b, t, alpha);
    return alpha[0] > alpha[1] ? 0 : 1;
}
