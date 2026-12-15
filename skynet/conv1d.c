void conv1d(const float *in, int n, const float *k, int m, float *out) {
    for (int i = 0; i <= n - m; i++) {
void skynet_conv1d(const float *in, size_t n, const float *k, size_t m, float *out) {
    for (size_t i = 0; i <= n - m; ++i) {
        float s = 0.0f;
        for (size_t j = 0; j < m; ++j) {
            s += in[i + j] * k[j];
        }
        out[i] = s;
    }
}

        float s = 0.0f;
        for (int j = 0; j < m; j++) s += in[i + j] * k[j];
        out[i] = s;
    }
}
