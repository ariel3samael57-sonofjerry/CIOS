#include <stdint.h>

static int test_add(void) {
    int64_t a = 1, b = 2;
    return (a + b) == 3 ? 0 : 1;
}

int main(void) {
    return test_add();
}
