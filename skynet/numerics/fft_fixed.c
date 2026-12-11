#include <stdint.h>

void fft_fixed(int32_t *re, int32_t *im, int n) {
    if (n <= 1) return;
    int32_t tr = re[1];
    int32_t ti = im[1];
    re[1] = re[0] - tr;
    im[1] = im[0] - ti;
    re[0] += tr;
    im[0] += ti;
    fft_fixed(re, im, n/2);
    fft_fixed(re + n/2, im + n/2, n/2);
}
