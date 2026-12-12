#include "evolve.h"

static double mean_dev(const double *x, int n, double m) {
    double s = 0; for (int i=0;i<n;i++) s += (x[i]>m ? x[i]-m : m-x[i]); return s/n;
}

double cci(const double *high, const double *low, const double *close, int n) {
    double tp[32], sum=0; if (n>32) n=32;
    for (int i=0;i<n;i++) { tp[i]=(high[i]+low[i]+close[i])/3; sum+=tp[i]; }
    double sma = sum/n, md = mean_dev(tp,n,sma);
    return (tp[n-1]-sma)/(0.015*md);
}
/* evolve/indicators/cci.c */
#include <stdint.h>
double cci(const double *tp, int n, double sma, double md) {
    if (n <= 0 || md == 0.0) return 0.0;
    return (tp[n-1] - sma) / (0.015 * md);
}
