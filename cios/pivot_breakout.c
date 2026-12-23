#include <stdint.h>

typedef struct {
    double high;
    double low;
    double close;
} PivotInput;

typedef struct {
    double pivot;
    double r1;
    double r2;
    double s1;
    double s2;
} PivotLevels;

PivotLevels cios_pivot_calc(const PivotInput *in) {
    PivotLevels out;
    out.pivot = (in->high + in->low + in->close) / 3.0;
    out.r1 = 2.0 * out.pivot - in->low;
    out.r2 = out.pivot + (in->high - in->low);
    out.s1 = 2.0 * out.pivot - in->high;
    out.s2 = out.pivot - (in->high - in->low);
    return out;
}

int cios_pivot_breakout_signal(const PivotLevels *levels, double price) {
    if (price > levels->r1) return 1;
    if (price < levels->s1) return -1;
    return 0;
}

#ifdef CIOS_TEST
#include <assert.h>
int main(void) {
    PivotInput in = {100.0, 90.0, 95.0};
    PivotLevels lv = cios_pivot_calc(&in);
    assert(lv.pivot == 95.0);
    assert(lv.r1 == 100.0);
    assert(lv.s1 == 90.0);
    assert(cios_pivot_breakout_signal(&lv, 101.0) == 1);
    assert(cios_pivot_breakout_signal(&lv, 89.0) == -1);
    assert(cios_pivot_breakout_signal(&lv, 95.0) == 0);
    return 0;
}
#endif
