#include <stddef.h>

void skynet_signal_1d_convolve(const float *in, size_t n,
                               const float *k, size_t kn,
                               float *out) {
    for (size_t i = 0; i < n; ++i) {
        float s = 0.0f;
        for (size_t j = 0; j < kn && i + j < n; ++j)
            s += in[i + j] * k[j];
        out[i] = s;
    }
}
