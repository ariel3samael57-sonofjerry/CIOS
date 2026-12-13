#include <stdbool.h>
#include <stdint.h>

bool test_m0_memory_map(void) {
    extern uintptr_t __m0_start;
    extern uintptr_t __m0_end;
    return ((uintptr_t)&__m0_end > (uintptr_t)&__m0_start);
}

int main(void) {
    return test_m0_memory_map() ? 0 : 1;
}
