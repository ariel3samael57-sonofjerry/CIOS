#include <stdint.h>
static int test_edge(void) {
    int64_t a = 0x7FFFFFFFFFFFFFFFL;
    int64_t b = a + 1; /* overflow */
    if (b != -9223372036854775808LL) return 1;
    int64_t c = -a;
    if (c != -9223372036854775808LL) return 2;
    return 0;
}
int main(void) { return test_edge(); }
