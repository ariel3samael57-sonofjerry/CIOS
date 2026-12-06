/* Host test for krakenbot/fitness.c Calmar ratio (paper-only metric). */
#include <math.h>
#include <stdio.h>
#include "../krakenbot/fitness.h"

static int fails = 0;
#define NEAR(a, b, eps, msg) do { double _a = (a), _b = (b); \
    if (fabs(_a - _b) > (eps)) { printf("FAIL %s: got %.6f want %.6f\n", msg, _a, _b); fails++; } } while (0)

int main(void) {
    /* 1 year of daily bars: 100 -> 120 with a 10% dip from 110 to 99. */
    double eq[366];
    for (int i = 0; i <= 100; i++) eq[i] = 100.0 + 10.0 * i / 100.0;   /* -> 110 */
    for (int i = 101; i <= 150; i++) eq[i] = 110.0 - 11.0 * (i - 100) / 50.0; /* -> 99 */
    for (int i = 151; i <= 365; i++) eq[i] = 99.0 + 21.0 * (i - 150) / 215.0; /* -> 120 */
    NEAR(fitness_max_drawdown(eq, 366), 0.10, 1e-9, "max drawdown 10%");
    NEAR(fitness_calmar(eq, 366, 365.0), 0.20 / 0.10, 1e-6, "calmar = 20% / 10%");

    /* Two years to the same end: annualized return ~9.54%. */
    NEAR(fitness_calmar(eq, 366, 182.5), (sqrt(1.2) - 1.0) / 0.10, 1e-6, "calmar annualizes");

    /* Losing run: negative Calmar. 100 -> 80 straight down over a year. */
    double lose[3] = {100.0, 90.0, 80.0};
    NEAR(fitness_calmar(lose, 3, 2.0), -0.20 / 0.20, 1e-9, "losing calmar -1");

    /* Zero drawdown: capped, not infinite. */
    double up[3] = {100.0, 101.0, 102.0};
    NEAR(fitness_calmar(up, 3, 2.0), FITNESS_CALMAR_CAP, 1e-12, "flat-up capped");
    double flat[3] = {100.0, 100.0, 100.0};
    NEAR(fitness_calmar(flat, 3, 2.0), 0.0, 1e-12, "flat zero");

    /* Guards. */
    NEAR(fitness_calmar(NULL, 3, 2.0), 0.0, 0, "NULL");
    NEAR(fitness_calmar(up, 1, 2.0), 0.0, 0, "n<2");
    NEAR(fitness_calmar(up, 3, 0.0), 0.0, 0, "periods 0");
    double bust[3] = {100.0, 50.0, 0.0};
    NEAR(fitness_calmar(bust, 3, 2.0), 0.0, 0, "busted equity");
    double neg[2] = {-5.0, 10.0};
    NEAR(fitness_calmar(neg, 2, 1.0), 0.0, 0, "negative start");

    /* Clamp on huge ratios. */
    double spike[3] = {100.0, 99.99, 1000.0};
    NEAR(fitness_calmar(spike, 3, 365.0), FITNESS_CALMAR_CAP, 1e-12, "clamped");

    /* Weighted fitness keeps fitness_paper damping and rewards Calmar. */
    double base = fitness_paper(20.0, 11.0, 10);
    NEAR(fitness_paper_calmar(eq, 366, 10, 365.0, 0.5), base * (1.0 + 0.5 * 2.0), 1e-6, "weighted");
    NEAR(fitness_paper_calmar(eq, 366, 0, 365.0, 0.5), 0.0, 0, "no trades");

    if (fails) { printf("krakenbot fitness calmar: %d failure(s)\n", fails); return 1; }
    printf("krakenbot fitness calmar: ok (14 checks)\n");
    return 0;
}
