#include <stddef.h>

int linter_unused_var(const char *src, size_t len) {
    int unused = 0;
    for (size_t i = 0; i + 4 < len; i++) {
        if (src[i] == 'i' && src[i+1] == 'n' && src[i+2] == 't' && src[i+3] == ' ') {
            unused++;
        }
    }
    return unused;
}
