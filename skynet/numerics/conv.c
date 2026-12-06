#include <stddef.h>

void skynet_conv1d(const float *in, size_t in_len,
                   const float *k, size_t k_len,
                   float *out) {
    for (size_t i = 0; i <= in_len - k_len; ++i) {
        float s = 0.0f;
        for (size_t j = 0; j < k_len; ++j)
            s += in[i + j] * k[j];
        out[i] = s;
    }
}
