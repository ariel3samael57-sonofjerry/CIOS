void skynet_linalg_transpose(double *m, int n) {
    for (int i = 0; i < n; i++)
        for (int j = i + 1; j < n; j++) {
            double t = m[i*n + j];
            m[i*n + j] = m[j*n + i];
            m[j*n + i] = t;
        }
}
