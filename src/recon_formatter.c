#include <stddef.h>

void recon_format(const char *in, char *out, size_t n) {
    if (!in || !out || n == 0) return;
    /* skeleton: copy until limit */
    size_t i = 0;
    while (i + 1 < n && in[i]) { out[i] = in[i]; i++; }
    out[i] = '\0';
}
#include <stddef.h>

void recon_format(const char *input, char *output, size_t outlen) {
    if (!input || !output || outlen == 0) return;
    /* skeleton: copy-through */
    output[0] = '\0';
}
