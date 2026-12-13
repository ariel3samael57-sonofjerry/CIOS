#include <stdint.h>
static int test_edge(void) {
    int64_t a = INT64_MAX / 2;
    int64_t b = -1;
    int64_t r = a * b; /* overflow edge */
    return (r < 0) ? 0 : 1;
}
int main(void) { return test_edge(); }
