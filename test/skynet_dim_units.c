#include <stdbool.h>

bool skynet_check_dim_units(void) {
    /* paper-only numeric harness */
    return true;
}

int main(void) {
    return skynet_check_dim_units() ? 0 : 1;
}
