#include <seal/fft.h>
#include <seal/complex.h>
#include <stdint.h>

static void bit_reverse(seal_complex_t *a, size_t n)
{
    size_t j = 0;
    for (size_t i = 1; i < n; i++) {
        size_t bit = n >> 1;
        for (; j & bit; bit >>= 1)
            j ^= bit;
        j ^= bit;
        if (i < j) {
            seal_complex_t tmp = a[i];
            a[i] = a[j];
            a[j] = tmp;
        }
    }
}

void seal_fft(seal_complex_t *a, size_t n, int inverse)
{
    if (n == 0 || (n & (n - 1)) != 0)
        return;

    bit_reverse(a, n);

    for (size_t len = 2; len <= n; len <<= 1) {
        double ang = 2 * SEAL_PI / len * (inverse ? -1 : 1);
        seal_complex_t wlen = { cos(ang), sin(ang) };
        for (size_t i = 0; i < n; i += len) {
            seal_complex_t w = { 1.0, 0.0 };
            for (size_t j = 0; j < len / 2; j++) {
                seal_complex_t u = a[i + j];
                seal_complex_t v = seal_complex_mul(a[i + j + len/2], w);
                a[i + j] = seal_complex_add(u, v);
                a[i + j + len/2] = seal_complex_sub(u, v);
                w = seal_complex_mul(w, wlen);
            }
        }
    }

    if (inverse) {
        for (size_t i = 0; i < n; i++) {
            a[i].re /= n;
            a[i].im /= n;
        }
    }
}

void seal_fft_real(const double *in, seal_complex_t *out, size_t n)
{
    for (size_t i = 0; i < n; i++) {
        out[i].re = in[i];
        out[i].im = 0.0;
    }
    seal_fft(out, n, 0);
}

void seal_ifft_real(const seal_complex_t *in, double *out, size_t n)
{
    seal_complex_t *tmp = (seal_complex_t *)in;
    seal_fft(tmp, n, 1);
    for (size_t i = 0; i < n; i++)
        out[i] = tmp[i].re;
}

size_t seal_fft_next_pow2(size_t n)
{
    if (n == 0) return 1;
    n--;
    n |= n >> 1;
    n |= n >> 2;
    n |= n >> 4;
    n |= n >> 8;
    n |= n >> 16;
    n |= n >> 32;
    return n + 1;
}

int seal_fft_convolve(const double *a, size_t na,
                      const double *b, size_t nb,
                      double *out)
{
    size_t n = seal_fft_next_pow2(na + nb - 1);
    seal_complex_t *fa = (seal_complex_t *)seal_alloc(n * sizeof(seal_complex_t));
    seal_complex_t *fb = (seal_complex_t *)seal_alloc(n * sizeof(seal_complex_t));
    if (!fa || !fb) {
        seal_free(fa);
        seal_free(fb);
        return -1;
    }

    for (size_t i = 0; i < n; i++) {
        fa[i].re = (i < na) ? a[i] : 0.0;
        fa[i].im = 0.0;
        fb[i].re = (i < nb) ? b[i] : 0.0;
        fb[i].im = 0.0;
    }

    seal_fft(fa, n, 0);
    seal_fft(fb, n, 0);

    for (size_t i = 0; i < n; i++)
        fa[i] = seal_complex_mul(fa[i], fb[i]);

    seal_fft(fa, n, 1);

    for (size_t i = 0; i < na + nb - 1; i++)
        out[i] = fa[i].re;

    seal_free(fa);
    seal_free(fb);
    return 0;
}
/* FFT primitive stub (SEAL, paper-only) */
void seal_fft_stub(int n) {
    (void)n;
    /* exercised by signal filter app */
}
