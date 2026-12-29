#include <stdbool.h>

bool formal_verify_guards(void) {
    int guard_a = 1;
    int guard_b = 2;
    if (guard_a + guard_b != 3) return false;
    if (guard_a * guard_b != 2) return false;
    return true;
}
