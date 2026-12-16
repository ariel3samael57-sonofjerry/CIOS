#include "matrix.h"

void kalman_predict(matrix_t *x, matrix_t *P, const matrix_t *F, const matrix_t *Q) {
    matrix_mul(x, F, x);
    matrix_mul(P, F, P);
    matrix_add(P, Q, P);
}

void kalman_update(matrix_t *x, matrix_t *P, const matrix_t *z, const matrix_t *H, const matrix_t *R) {
    matrix_t y, S, K;
    matrix_mul(&y, H, x);
    matrix_sub(&y, z, &y);
    matrix_mul(&S, H, P);
    matrix_mul(&S, &S, H);
    matrix_add(&S, R, &S);
    matrix_mul(&K, P, H);
    matrix_div(&K, &S, &K);
    matrix_mul(x, &K, &y);
}
