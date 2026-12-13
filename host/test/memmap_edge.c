#include <stddef.h>
#include <stdint.h>
int test_memmap_null(void) { return memmap_validate(NULL, 0) == 0; }
int test_memmap_max(void) { return memmap_validate((void*)UINTPTR_MAX, 1) == -1; }
int test_memmap_zero_len(void) { char b[1]; return memmap_validate(b, 0) == -1; }
int main(void) { return test_memmap_null() && test_memmap_max() && test_memmap_zero_len() ? 0 : 1; }
