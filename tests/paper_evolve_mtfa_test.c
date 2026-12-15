#include <assert.h>
#include <stddef.h>

static int agg_multi_timeframe(const int *frames, size_t n) {
    int sum = 0;
    for (size_t i = 0; i < n; i++) sum += frames[i];
    return sum / (int)n;
}

int main(void) {
    int f1[] = {10, 20, 30};
    assert(agg_multi_timeframe(f1, 3) == 20);
    int f2[] = {5, 5, 5, 5};
    assert(agg_multi_timeframe(f2, 4) == 5);
    return 0;
}
