#include <assert.h>
#include <stddef.h>

static size_t drawdown_recovery_time(const double *equity, size_t n) {
    if (!equity || n < 2) return 0;
    size_t peak = 0, rec = 0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > equity[peak]) peak = i;
        else if (equity[i] >= equity[peak] && rec == 0) rec = i - peak;
    }
    return rec;
}

int main(void) {
    double eq[] = {100.0, 90.0, 95.0, 110.0};
    assert(drawdown_recovery_time(eq, 4) == 2);
    assert(drawdown_recovery_time(NULL, 0) == 0);
    return 0;
}
