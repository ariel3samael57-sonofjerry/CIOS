#include <math.h>
static double slope_filter(double *x, double *y, int n) {
    double sx=0,sy=0,sxy=0,sxx=0;
    for(int i=0;i<n;i++){sx+=x[i];sy+=y[i];sxy+=x[i]*y[i];sxx+=x[i]*x[i];}
    double den=n*sxx-sx*sx; if(den==0)return 0;
    return (n*sxy-sx*sy)/den;
}
