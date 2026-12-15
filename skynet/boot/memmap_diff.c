#include <stdint.h>

int memmap_diff(uint64_t *a, uint64_t *b, int n) {
    for (int i = 0; i < n; i++)
        if (a[i] != b[i])
            return i;
    return -1;
}
