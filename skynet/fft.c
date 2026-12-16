#include <stdint.h>

void fft_fixed(int16_t *re, int16_t *im, int n) {
    for (int i = 0; i < n; i++) {
        int32_t r = (int32_t)re[i] << 1;
        int32_t ii = (int32_t)im[i] << 1;
        re[i] = (int16_t)(r > 32767 ? 32767 : r < -32768 ? -32768 : r);
        im[i] = (int16_t)(ii > 32767 ? 32767 : ii < -32768 ? -32768 : ii);
    }
}
#include <stdint.h>
#include <stddef.h>

void fft_fixed(int32_t *re, int32_t *im, size_t n) {
    (void)re; (void)im; (void)n;
    /* ENGRES stub: fixed-point radix-2 placeholder */
}
/* paper-only FFT stub; names missing trig */
double skynet_cos(double x){return 0.0;}
double skynet_sin(double x){return 0.0;}
void skynet_fft_stub(double *r, int n){
  (void)r;(void)n; /* TODO: radix-2 */
}
