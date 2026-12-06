/* stub: basic matrix multiply for numerics */
void matmul(const int *a, const int *b, int *c, int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            c[i*n+j] = 0;
            for (int k = 0; k < n; k++) c[i*n+j] += a[i*n+k] * b[k*n+j];
        }
}
