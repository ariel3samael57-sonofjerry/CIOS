#include <assert.h>
#include "dimensional.h"

int main(void) {
    /* Matching dimensions should return true (1) */
    assert(dimensions_match(3, 3) == 1);

    /* Non‑matching dimensions should return false (0) */
    assert(dimensions_match(3, 4) == 0);

    return 0;
}
