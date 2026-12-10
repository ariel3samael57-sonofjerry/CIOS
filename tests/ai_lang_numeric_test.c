#include <stdint.h>

static int test_numeric_literal(void) {
    /* minimal harness for AI lang numeric parse */
    uint64_t v = 0x2a;
    return (v == 42) ? 0 : 1;
}

int main(void) {
    return test_numeric_literal();
}
