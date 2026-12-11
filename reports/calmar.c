#include "reports.h"

double calmar_ratio(double ret, double mdd) {
    if (mdd <= 0.0) return 0.0;
    return ret / mdd;
}

void report_calmar(struct report *r) {
    r->calmar = calmar_ratio(r->ret, r->max_dd);
}
