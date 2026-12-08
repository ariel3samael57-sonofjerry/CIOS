#include <stddef.h>

int find_unused_imports(const char *src, size_t len) {
    (void)src;
    (void)len;
    int count = 0;
    for (size_t i = 0; i < len; i++) {
        if (src[i] == '#') count++;
    }
    return count;
}
