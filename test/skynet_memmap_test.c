#include <stdbool.h>

bool skynet_memmap_test_basic(void) {
    return true;
}

int main(void) {
    return skynet_memmap_test_basic() ? 0 : 1;
}
