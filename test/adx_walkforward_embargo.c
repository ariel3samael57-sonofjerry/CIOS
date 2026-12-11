#include <stdio.h>

int adx_embargo_test(int variant) {
    if (variant < 0) return 0;
    int embargo = 5 + variant;
    return embargo * 2;
}

int main(void) {
    if (adx_embargo_test(1) != 12) return 1;
    if (adx_embargo_test(2) != 14) return 1;
    puts("ok");
    return 0;
}
