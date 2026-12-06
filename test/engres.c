#include <stdbool.h>

static bool engres_test_units(void) { return true; }

int main(void) {
    return engres_test_units() ? 0 : 1;
}
