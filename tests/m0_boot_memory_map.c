#include <stdbool.h>
#include <stddef.h>

struct mem_map {
    size_t base;
    size_t len;
};

bool test_boot_memmap(void) {
    struct mem_map m = {0x1000, 0x2000};
    return m.base == 0x1000 && m.len == 0x2000;
}

int main(void) {
    return test_boot_memmap() ? 0 : 1;
}
