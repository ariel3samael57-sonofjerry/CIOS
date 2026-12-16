#include <stdint.h>

typedef struct { float re, im; } c32;

static void fft(c32 *x, int n) {
    if (n <= 1) return;
    c32 even[n/2], odd[n/2];
    for (int i = 0; i < n/2; i++) {
        even[i] = x[2*i];
        odd[i] = x[2*i+1];
    }
    fft(even, n/2);
    fft(odd, n/2);
    for (int k = 0; k < n/2; k++) {
        float t = -6.283185307f * k / n;
        c32 w = {__builtin_cosf(t), __builtin_sinf(t)};
        c32 o = {w.re*odd[k].re - w.im*odd[k].im, w.re*odd[k].im + w.im*odd[k].re};
        x[k] = (c32){even[k].re + o.re, even[k].im + o.im};
        x[k+n/2] = (c32){even[k].re - o.re, even[k].im - o.im};
    }
}

int main(void) {
    c32 v[4] = {{1,0},{0,0},{0,0},{0,0}};
    fft(v, 4);
    return (int)(v[0].re + v[1].re);
}
