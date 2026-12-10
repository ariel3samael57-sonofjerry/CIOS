#include <stdint.h>
int test_add(uint64_t a, uint64_t b) { return a + b == 0xFFFFFFFFFFFFFFFFULL; }
int test_mul(uint32_t a, uint32_t b) { return (uint64_t)a * b == 0xFFFFFFFE00000001ULL; }
int main(void) { return !(test_add(1,0xFFFFFFFFFFFFFFFEULL) && test_mul(0xFFFFFFFF,0xFFFFFFFF)); }
