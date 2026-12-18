#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double high;
    double low;
    double close;
} PivotBar;

typedef struct {
    double pivot;
    double r1;
    double s1;
    bool breakout_up;
    bool breakout_down;
} PivotBreakout;

PivotBreakout pivot_breakout_calc(const PivotBar *bars, size_t n) {
    if (n < 3) {
        return (PivotBreakout){0.0, 0.0, 0.0, false, false};
    }

    const PivotBar *prev = &bars[n - 2];
    const PivotBar *curr = &bars[n - 1];

    double pivot = (prev->high + prev->low + prev->close) / 3.0;
    double r1 = 2.0 * pivot - prev->low;
    double s1 = 2.0 * pivot - prev->high;

    bool breakout_up = curr->close > r1;
    bool breakout_down = curr->close < s1;

    return (PivotBreakout){pivot, r1, s1, breakout_up, breakout_down};
}

bool pivot_breakout_test(void) {
    PivotBar bars[3] = {
        {100.0, 90.0, 95.0},
        {105.0, 95.0, 100.0},
        {110.0, 100.0, 108.0}
    };

    PivotBreakout pb = pivot_breakout_calc(bars, 3);

    if (pb.pivot != 98.33333333333333) return false;
    if (pb.r1 != 101.66666666666667) return false;
    if (pb.s1 != 95.0) return false;
    if (!pb.breakout_up) return false;
    return true;
}
