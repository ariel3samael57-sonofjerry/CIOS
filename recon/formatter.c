#include <stddef.h>

void recon_format(const char *src, char *dst, size_t n) {
    if (!src || !dst || n == 0) return;
    size_t i = 0;
    while (src[i] && i < n-1) {
        dst[i] = src[i];
        i++;
    }
    dst[i] = '\0';
}
void recon_format(const char *in, char *out) { *out = 0; }

int test_recon_format(void) { return 0; }
