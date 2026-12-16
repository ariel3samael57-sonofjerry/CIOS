#include <stdint.h>

int adx_walkforward_test(const int16_t *adx, int n, int16_t thresh) {
    int passes = 0;
    for (int i = 20; i < n; i += 20) {
        int range = 0;
        for (int j = i-20; j < i; j++) if (adx[j] < thresh) range++;
        if (range > 12) passes++;
    }
    return passes;
}

int main(void) {
    int16_t adx[60] = {15,18,22,19,14,12,11,13,17,21,25,28,24,20,16,14,12,11,13,15,
                       18,22,19,14,12,11,13,17,21,25,28,24,20,16,14,12,11,13,15,18,
                       22,19,14,12,11,13,17,21,25,28,24,20,16,14,12,11,13,15,18,22};
    return adx_walkforward_test(adx, 60, 20) == 2 ? 0 : 1;
}
