#include <stddef.h>

void recon_transpose(const int *in, int *out, size_t n) {
    for (size_t i = 0; i < n; i++)
        for (size_t j = 0; j < n; j++)
            out[j * n + i] = in[i * n + j];
}
