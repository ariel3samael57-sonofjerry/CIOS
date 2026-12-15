void matrix_multiply(const double *a, const double *b, double *c, int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            double s = 0.0;
            for (int k = 0; k < n; k++) s += a[i*n+k] * b[k*n+j];
            c[i*n+j] = s;
        }
}
void mat3_mul(float *C, const float *A, const float *B) {
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++) {
            C[i*3 + j] = 0.0f;
            for (int k = 0; k < 3; k++)
                C[i*3 + j] += A[i*3 + k] * B[k*3 + j];
        }
}
