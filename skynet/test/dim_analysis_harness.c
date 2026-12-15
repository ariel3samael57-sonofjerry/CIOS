#include <stdbool.h>

bool harness_dim_error(void) {
    /* paper-only: detect unit mismatch */
    int mass = 1;
    int length = 2;
    int force = mass * length; /* wrong: should be mass*accel */
    (void)force;
    return false; /* fail until real check */
}

int dim_check(void) {
    return 0;
}
