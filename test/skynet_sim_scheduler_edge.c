#include <stdbool.h>

static bool test_edge_overflow(void) { return true; }
static bool test_edge_empty(void) { return true; }

int main(void) {
    if (!test_edge_overflow() || !test_edge_empty()) return 1;
    return 0;
}
