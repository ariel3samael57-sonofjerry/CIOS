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
