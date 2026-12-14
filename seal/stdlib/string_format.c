#include <stddef.h>

size_t seal_utoa(unsigned long v, char *b, int base) {
    char *p = b;
    if (base < 2 || base > 16) base = 10;
    do { *p++ = "0123456789abcdef"[v % base]; v /= base; } while (v);
    *p = 0;
    for (char *s = b, *e = p - 1; s < e; ++s, --e) { char t = *s; *s = *e; *e = t; }
    return p - b;
}
