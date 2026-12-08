#include "cios.h"

static double calmar_ratio(double ret, double mdd) {
    return mdd > 0.0 ? ret / mdd : 0.0;
}

void paper_krakenbot_summary(double ret, double mdd) {
    cios_report("calmar=%.4f\n", calmar_ratio(ret, mdd));
}
