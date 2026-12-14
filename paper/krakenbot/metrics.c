#include <math.h>
double calmar_ratio(double ann_return, double max_dd) {
    if (max_dd <= 0.0) return 0.0;
    return ann_return / max_dd;
}
