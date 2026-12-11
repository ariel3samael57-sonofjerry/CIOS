#include <stdio.h>
static double ema(double x, double a, double *s) { *s = *s ? *s * a + x * (1-a) : x; return *s; }
int main(void) {
    double s1=0, s2=0; int regime=0;
    for (int i=0; i<20; i++) {
        double p = 100 + i*0.5;
        double e1 = ema(p, 0.9, &s1);
        double e2 = ema(p, 0.2, &s2);
        regime = (e1 > e2) ? 1 : 2;
        printf("%d %.2f %d\n", i, p, regime);
    }
    return 0;
}
