#include <stdint.h>

void conv1d(const int16_t *sig, size_t sig_len,
            const int16_t *k, size_t k_len,
            int16_t *out) {
    for (size_t i = 0; i <= sig_len - k_len; ++i) {
        int32_t acc = 0;
        for (size_t j = 0; j < k_len; ++j)
            acc += (int32_t)sig[i + j] * k[j];
        out[i] = (int16_t)acc;
    }
}
