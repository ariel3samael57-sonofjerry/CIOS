#include <stdint.h>
static int test_fp_add(void) {
    int64_t a = 0x00010000, b = 0x00020000;
    return (a + b) == 0x00030000;
}
int main(void) {
    return test_fp_add() ? 0 : 1;
}
