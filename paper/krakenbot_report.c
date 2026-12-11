#include "cios.h"

void paper_krakenbot_report(double h, double l, double c) {
    double pp = (h + l + c) / 3.0;
    double r1 = 2*pp - l;
    double s1 = 2*pp - h;
    cios_log("PP %.2f R1 %.2f S1 %.2f\n", pp, r1, s1);
}
