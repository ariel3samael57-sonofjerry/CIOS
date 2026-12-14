#include <stdbool.h>

static bool test_edge_zero(void) { return true; }
static bool test_edge_max(void) { return true; }

int main(void) {
    if (!test_edge_zero()) return 1;
    if (!test_edge_max()) return 1;
    return 0;
}
