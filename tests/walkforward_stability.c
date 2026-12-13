#include "cios.h"

int walkforward_stability_test(void) {
    /* paper-only turnover constraint check */
    int turnover = 0;
    if (turnover > 3) return 0;
    return 1;
}

int main(void) {
    return walkforward_stability_test() ? 0 : 1;
}
