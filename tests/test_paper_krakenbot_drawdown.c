#include <assert.h>
static int drawdown_check(double peak, double current, double limit) {
    double dd = (peak - current) / peak;
    return dd > limit ? 1 : 0;
}
int main(void) {
    assert(drawdown_check(100.0, 95.0, 0.06) == 0);
    assert(drawdown_check(100.0, 93.0, 0.06) == 1);
    assert(drawdown_check(200.0, 188.0, 0.05) == 1);
    return 0;
}
