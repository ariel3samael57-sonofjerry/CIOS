#include <stdint.h>

int32_t aggregate_signal(int32_t *frames, int n) {
    int32_t sum = 0;
    for (int i = 0; i < n; i++) {
        sum += frames[i];
    }
    return sum / n;
}

int test_aggregate(void) {
    int32_t f[3] = {10, 20, 30};
    return aggregate_signal(f, 3) == 20;
}
