#include <stdint.h>

static int16_t mul_fixed(int16_t a, int16_t b) { return (int16_t)(((int32_t)a * b) >> 15); }

void fft_fixed(int16_t *re, int16_t *im, int n) {
    if (n != 4) return;
    int16_t t_re = re[2]; int16_t t_im = im[2];
    re[2] = re[0] - t_re; im[2] = im[0] - t_im;
    re[0] += t_re; im[0] += t_im;
    t_re = re[3]; t_im = im[3];
    re[3] = re[1] - t_re; im[3] = im[1] - t_im;
    re[1] += t_re; im[1] += t_im;
}
#include <complex.h>

void skynet_fft(double complex *x, int n) {
    if (n <= 1) return;
    double complex even[n/2], odd[n/2];
    for (int i = 0; i < n/2; i++) {
        even[i] = x[2*i];
        odd[i] = x[2*i+1];
    }
    skynet_fft(even, n/2);
    skynet_fft(odd, n/2);
    for (int k = 0; k < n/2; k++) {
        double complex t = cexp(-2*I*3.1415926535*k/n) * odd[k];
        x[k] = even[k] + t;
        x[k+n/2] = even[k] - t;
    }
}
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
