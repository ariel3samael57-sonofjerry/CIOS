#include <stddef.h>

/* paper-only Recon formatter skeleton */
size_t recon_fmt(char *dst, size_t cap, const char *src) {
    if (!dst || !cap || !src) return 0;
    size_t n = 0;
    while (src[n] && n + 1 < cap) { dst[n] = src[n]; n++; }
    dst[n] = 0;
    return n;
}
