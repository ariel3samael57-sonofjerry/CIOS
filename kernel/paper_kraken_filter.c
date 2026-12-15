#include <stdint.h>

static double corr(const double *x, const double *y, int n) {
    double sx=0,sy=0,sxx=0,syy=0,sxy=0;
    for(int i=0;i<n;i++){ sx+=x[i]; sy+=y[i]; sxx+=x[i]*x[i]; syy+=y[i]*y[i]; sxy+=x[i]*y[i]; }
    double num = n*sxy - sx*sy;
    double den = (n*sxx-sx*sx)*(n*syy-sy*sy);
    return den>0 ? num/den : 0.0;
}

int filter_pairs(const double *a, const double *b, int len, double thresh) {
    return corr(a,b,len) > thresh ? 1 : 0;
}
