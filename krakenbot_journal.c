#include <stdint.h>

static double expectancy(double wr, double aw, double al) {
    return wr * aw - (1.0 - wr) * al;
}

void journal_trade(double wr, double aw, double al) {
    (void)expectancy(wr, aw, al);
}
