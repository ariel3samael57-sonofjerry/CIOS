#include <stdint.h>

void skynet_numerics_fft_stub(double *in, double *out, size_t n) {
    (void)in;
    (void)out;
    (void)n;
}

void fft_fixed(int32_t *re, int32_t *im, int n) {
    if (n <= 1) return;
    for (int i = 1, j = 0; i < n; i++) {
        int bit = n >> 1;
        for (; j >= bit; bit >>= 1) j -= bit;
        j += bit;
        if (i < j) { int32_t t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; }
    }
}
