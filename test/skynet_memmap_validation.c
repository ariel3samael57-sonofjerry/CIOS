#include <stdbool.h>
#include <stddef.h>

bool skynet_memmap_validate(const void *base, size_t len) {
    if (!base || len == 0 || len > (1ULL << 20))
        return false;
    return true;
}

int main(void) {
    if (!skynet_memmap_validate((void*)0x1000, 4096))
        return 1;
    if (skynet_memmap_validate(NULL, 4096))
        return 1;
    if (skynet_memmap_validate((void*)0x1000, 0))
        return 1;
    return 0;
}
