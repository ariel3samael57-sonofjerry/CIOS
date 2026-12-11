#include "seal.h"

int stem_calc(int a, int b, seal_unit_t u) {
    if (u == SEAL_ADD) return a + b;
    if (u == SEAL_MUL) return a * b;
    return 0;
}

int main(void) {
    return stem_calc(2, 3, SEAL_ADD);
}
