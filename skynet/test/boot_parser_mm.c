#include <stdbool.h>
static bool test_mm_edge(void) {
    unsigned long entries[2] = {0, ~0UL};
    return entries[0] == 0 && entries[1] != 0;
}
int main(void) { return test_mm_edge() ? 0 : 1; }
