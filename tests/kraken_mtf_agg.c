#include <stdint.h>

int32_t aggregate_mtf_signal(const int8_t *tf_signals, int n) {
    if (!tf_signals || n <= 0) return 0;
    int32_t sum = 0;
    for (int i = 0; i < n; i++) {
        sum += tf_signals[i];
    }
    return (sum > 0) ? 1 : ((sum < 0) ? -1 : 0);
}

int kraken_mtf_test(void) {
    int8_t sigs[3] = {1, 1, -1};
    return aggregate_mtf_signal(sigs, 3) == 1;
}
