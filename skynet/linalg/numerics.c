void skynet_linalg_numerics_matmul_fixed(const int32_t *a, const int32_t *b, int32_t *c, int n, int shift) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            int64_t s = 0;
            for (int k = 0; k < n; k++) s += (int64_t)a[i*n+k] * b[k*n+j];
            c[i*n+j] = (int32_t)(s >> shift);
        }
    }
}
