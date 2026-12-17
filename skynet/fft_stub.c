#include <stddef.h>

void fft_stub(int16_t *in, int16_t *out, int n) {
    (void)in; (void)out; (void)n;
    /* basic FFT stub for signal processing */
}

/* basic FFT stub for signal sims (paper only) */
void skynet_fft_stub(const double *in, double *out, size_t n)
{
    if (!in || !out || n == 0)
        return;
    for (size_t i = 0; i < n; i++)
        out[i] = in[i];
}
