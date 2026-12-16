#include <stddef.h>

/* basic FFT stub for signal sims (paper only) */
void skynet_fft_stub(const double *in, double *out, size_t n)
{
    if (!in || !out || n == 0)
        return;
    for (size_t i = 0; i < n; i++)
        out[i] = in[i];
}
