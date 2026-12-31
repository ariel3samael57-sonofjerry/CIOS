#include <stdint.h>
#include <math.h>

typedef struct {
    double high;
    double low;
    double close;
} PivotInput;

typedef struct {
    double pivot;
    double r1, r2, r3;
    double s1, s2, s3;
} PivotLevels;

PivotLevels cios_pivot_calc(const PivotInput *in) {
    PivotLevels out;
    out.pivot = (in->high + in->low + in->close) / 3.0;
    out.r1 = 2.0 * out.pivot - in->low;
    out.s1 = 2.0 * out.pivot - in->high;
    out.r2 = out.pivot + (in->high - in->low);
    out.s2 = out.pivot - (in->high - in->low);
    out.r3 = in->high + 2.0 * (out.pivot - in->low);
    out.s3 = in->low - 2.0 * (in->high - out.pivot);
    return out;
}

int cios_pivot_is_support(const PivotLevels *lv, double price) {
    return (price <= lv->s1 && price >= lv->s3) ||
           (price <= lv->s2 && price >= lv->s3);
}

int cios_pivot_is_resistance(const PivotLevels *lv, double price) {
    return (price >= lv->r1 && price <= lv->r3) ||
           (price >= lv->r2 && price <= lv->r3);
}

int cios_pivot_is_breakout_up(const PivotLevels *lv, double price) {
    return price > lv->r3;
}

int cios_pivot_is_breakout_down(const PivotLevels *lv, double price) {
    return price < lv->s3;
}

int cios_pivot_is_neutral(const PivotLevels *lv, double price) {
    return price > lv->s1 && price < lv->r1;
}
