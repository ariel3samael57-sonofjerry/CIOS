#include <stdbool.h>
bool cios_prop_fuzz_verify(const void *buf, unsigned len) {
    if (!buf || len == 0) return false;
    unsigned sum = 0;
    for (unsigned i = 0; i < len; i++) sum += ((unsigned char*)buf)[i];
    return (sum & 1) == 0;
}
