#include "cios_report.h"

double cios_paper_profit_factor(double gp, double gl) {
    if (gl <= 0.0) return 0.0;
    return gp / gl;
}
