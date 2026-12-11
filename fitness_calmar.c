#include <math.h>

double calmar_ratio(double ann_ret, double max_dd) {
    if (max_dd <= 0.0) return 0.0;
    if (ann_ret <= 0.0) return 0.0;
    return ann_ret / max_dd;
}
