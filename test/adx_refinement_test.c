#include "adx.h"

int test_adx_refine(void) {
    int adx = 25;
    int refined = adx_refine(adx, 30);
    return refined == 1 ? 0 : 1;
}

int main(void) {
    return test_adx_refine();
}
