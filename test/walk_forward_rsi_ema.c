#include <stdint.h>
static int walk_forward_rsi_ema(uint64_t *slices, int n) {
    int stable = 0;
    for (int w = 0; w < n-2; w++) {
        int train = (slices[w] > 30 && slices[w] < 70) ? 1 : 0;
        int test = (slices[w+1] > slices[w+2]) ? 1 : 0;
        if (train && test) stable++;
    }
    return stable;
}
int main(void) { return walk_forward_rsi_ema(0,0); }
