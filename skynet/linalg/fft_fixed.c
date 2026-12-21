#include <stdint.h>
#include <string.h>

/*
 * Fixed-point FFT for signal processing.
 * Uses Q15.16 format (16-bit integer, 16-bit fractional).
 * Paper-only implementation.
 */

typedef struct {
    int32_t re;
    int32_t im;
} cplx_t;

/* Multiply two Q15.16 complex numbers */
static cplx_t cplx_mul(cplx_t a, cplx_t b) {
    cplx_t r;
    int64_t re = ((int64_t)a.re * b.re - (int64_t)a.im * b.im) >> 16;
    int64_t im = ((int64_t)a.re * b.im + (int64_t)a.im * b.re) >> 16;
    r.re = (int32_t)re;
    r.im = (int32_t)im;
    return r;
}

/* Add two Q15.16 complex numbers */
static cplx_t cplx_add(cplx_t a, cplx_t b) {
    cplx_t r;
    r.re = a.re + b.re;
    r.im = a.im + b.im;
    return r;
}

/* Subtract two Q15.16 complex numbers */
static cplx_t cplx_sub(cplx_t a, cplx_t b) {
    cplx_t r;
    r.re = a.re - b.re;
    r.im = a.im - b.im;
    return r;
}

/* Compute twiddle factor W^k for FFT of size n */
static cplx_t twiddle(int k, int n) {
    cplx_t w;
    /* Approximate cos and sin using fixed-point lookup or simple approximation */
    /* For paper-only, use a simple approximation: W = e^(-2*pi*i*k/n) */
    /* Using a basic fixed-point approximation for cos and sin */
    int32_t angle = (int32_t)((int64_t)k * 0x100000000LL / n); /* 32-bit angle in Q31 format */
    
    /* Simple fixed-point cos/sin approximation (paper-only, not high precision) */
    /* This is a placeholder for a proper fixed-point trig implementation */
    /* For now, use a linear approximation which is inaccurate but functional */
    double angle_rad = (double)angle / 0x100000000.0 * 2.0 * 3.14159265358979323846;
    double c = 1.0 - angle_rad * angle_rad / 2.0; /* cos approx */
    double s = angle_rad; /* sin approx */
    
    w.re = (int32_t)(c * 0x10000);
    w.im = (int32_t)(-s * 0x10000);
    return w;
}

/*
 * Perform in-place FFT on array of size n (must be power of 2).
 * Input: x[0..n-1] in Q15.16 format
 * Output: x[0..n-1] in Q15.16 format (frequency domain)
 */
void fft_fixed(cplx_t *x, int n) {
    if (n <= 1) return;
    
    /* Bit-reversal permutation */
    int i, j, k;
    for (i = 1, j = 0; i < n; i++) {
        int bit = n >> 1;
        for (; j & bit; bit >>= 1) {
            j ^= bit;
        }
        j ^= bit;
        if (i < j) {
            cplx_t tmp = x[i];
            x[i] = x[j];
            x[j] = tmp;
        }
    }
    
    /* Cooley-Tukey FFT */
    for (int len = 2; len <= n; len <<= 1) {
        int half = len >> 1;
        for (i = 0; i < n; i += len) {
            for (j = 0; j < half; j++) {
                cplx_t w = twiddle(j, len);
                cplx_t t = cplx_mul(w, x[i + j + half]);
                cplx_t u = x[i + j];
                x[i + j] = cplx_add(u, t);
                x[i + j + half] = cplx_sub(u, t);
            }
        }
    }
}

/*
 * Perform inverse FFT (IFFT) on array of size n (must be power of 2).
 * Input: x[0..n-1] in Q15.16 format (frequency domain)
 * Output: x[0..n-1] in Q15.16 format (time domain)
 */
void ifft_fixed(cplx_t *x, int n) {
    if (n <= 1) return;
    
    /* Conjugate input */
    for (int i = 0; i < n; i++) {
        x[i].im = -x[i].im;
    }
    
    /* Perform FFT */
    fft_fixed(x, n);
    
    /* Conjugate and scale by 1/n */
    for (int i = 0; i < n; i++) {
        x[i].im = -x[i].im;
        x[i].re = x[i].re / n;
        x[i].im = x[i].im / n;
    }
}

/*
 * Test function: verify FFT of a simple signal
 * Returns 0 on success, -1 on failure
 */
int test_fft_fixed(void) {
    const int n = 8;
    cplx_t x[8];
    cplx_t expected[8];
    
    /* Input: impulse at index 0 (DC component) */
    for (int i = 0; i < n; i++) {
        x[i].re = 0;
        x[i].im = 0;
    }
    x[0].re = 0x10000; /* 1.0 in Q15.16 */
    
    /* Expected: all bins should be 1.0/n in Q15.16 */
    int32_t expected_val = 0x10000 / n;
    for (int i = 0; i < n; i++) {
        expected[i].re = expected_val;
        expected[i].im = 0;
    }
    
    fft_fixed(x, n);
    
    /* Check with tolerance of 1 LSB */
    for (int i = 0; i < n; i++) {
        if (x[i].re < expected[i].re - 1 || x[i].re > expected[i].re + 1) {
            return -1;
        }
        if (x[i].im != 0) {
            return -1;
        }
    }
    
    return 0;
}

/*
 * Main test entry point
 */
int main(void) {
    int result = test_fft_fixed();
    return result;
}
