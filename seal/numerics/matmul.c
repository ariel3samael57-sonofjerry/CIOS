/* SEAL matrix mul primitive (paper) */
void seal_matmul(const int *a, const int *b, int *c,
                 unsigned m, unsigned n, unsigned p) {
    if (n == 0 || m == 0 || p == 0) return;
    for (unsigned i = 0; i < m; ++i)
        for (unsigned j = 0; j < p; ++j) {
            int s = 0;
            for (unsigned k = 0; k < n; ++k)
                s += a[i*n + k] * b[k*p + j];
            c[i*p + j] = s;
        }
}
