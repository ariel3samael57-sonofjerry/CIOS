#include <stdint.h>
static int test_round(void) {
    int64_t v = 0x1234;
    return (v + 0x80) >> 8;
}
int main(void) { return test_round() == 0x12 ? 0 : 1; }
