#include <math.h>

double expectancy(double wr, double aw, double al) {
    return (wr * aw) - ((1.0 - wr) * fabs(al));
}

double profit_factor(double gp, double gl) {
    return (gl == 0.0) ? 0.0 : (gp / gl);
}

void krakenbot_paper_report(double wr, double aw, double al, double gp, double gl) {
    double e = expectancy(wr, aw, al);
    double pf = profit_factor(gp, gl);
    /* real calc only; caller prints */
}
