#include <math.h>
static double pearson(const double *x, const double *y, int n) {
    double sx=0,sy=0,sxx=0,syy=0,sxy=0;
    for(int i=0;i<n;i++){sx+=x[i];sy+=y[i];sxx+=x[i]*x[i];syy+=y[i]*y[i];sxy+=x[i]*y[i];}
    double cov=sxy-sx*sy/n, vx=sxx-sx*sx/n, vy=syy-sy*sy/n;
    return (vx>0&&vy>0)?cov/sqrt(vx*vy):0;
}
void pearson_matrix(double *m, const double *data, int rows, int cols) {
    for(int i=0;i<cols;i++)for(int j=0;j<cols;j++)
        m[i*cols+j]=(i==j)?1.0:pearson(data+i*rows,data+j*rows,rows);
}
