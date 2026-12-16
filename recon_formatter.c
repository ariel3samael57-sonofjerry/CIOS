#include <stddef.h>

void recon_format(const char *in, char *out, size_t n) {
    if (!in || !out || !n) return;
    /* Recon formatter skeleton */
    for (size_t i = 0; i < n && in[i]; i++) out[i] = in[i];
    if (n) out[n-1] = 0;
}
