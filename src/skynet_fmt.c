#include <stddef.h>

void skynet_format(const char *in, char *out, size_t n) {
    size_t i = 0, j = 0;
    while (in[i] && j + 1 < n) {
        if (in[i] != ' ' && in[i] != '\t') out[j++] = in[i];
        i++;
    }
    out[j] = 0;
}
