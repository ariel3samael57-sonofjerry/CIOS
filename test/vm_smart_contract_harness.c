#include <stddef.h>

int vm_call_harness(const void *code, size_t len, void *result) {
    (void)code; (void)len; (void)result;
    return 0; /* real VM dispatch placeholder */
}

int main(void) {
    const unsigned char dummy[] = {0};
    int r = vm_call_harness(dummy, 0, NULL);
    return r == 0 ? 0 : 1;
}
