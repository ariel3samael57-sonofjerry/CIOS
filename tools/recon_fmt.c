#include <stdio.h>
#include <string.h>

int recon_fmt(const char *src, char *out, size_t out_len) {
    if (!src || !out || out_len == 0) return -1;
    size_t len = strlen(src);
    if (len + 1 > out_len) return -1;
    memcpy(out, src, len);
    out[len] = '\0';
    return 0;
}

int main(void) {
    return 0;
}
