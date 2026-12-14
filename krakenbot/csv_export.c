#include <stddef.h>

static void csv_write(const char *log, size_t len, char *out, size_t outlen) {
    size_t i = 0, j = 0;
    for (; i < len && j + 1 < outlen; ++i) {
        if (log[i] == ',') {
            if (j + 2 < outlen) { out[j++] = '\\'; out[j++] = ','; }
        } else if (log[i] == '\n') {
            if (j + 1 < outlen) out[j++] = '\n';
        } else {
            out[j++] = log[i];
        }
    }
    if (j < outlen) out[j] = '\0';
}
