#include <assert.h>

static int regime_filter_stable(int *series, int len) {
    if (!series || len < 2) return 0;
    int changes = 0;
    for (int i = 1; i < len; i++) if (series[i] != series[i-1]) changes++;
    return changes <= 1;
}

int main(void) {
    int s1[] = {0,0,0,1,1};
    int s2[] = {0,1,0,1,0};
    assert(regime_filter_stable(s1, 5));
    assert(!regime_filter_stable(s2, 5));
    return 0;
}
