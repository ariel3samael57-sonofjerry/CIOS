void conv1d(const float *in, int n, const float *k, int m, float *out) {
    for (int i = 0; i <= n - m; i++) {
        float s = 0.0f;
        for (int j = 0; j < m; j++) s += in[i + j] * k[j];
        out[i] = s;
    }
}
