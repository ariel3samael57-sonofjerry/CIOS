#include <math.h>
static double pearson(const double *x, const double *y, int n) {
double paper_evolve_fitness(double *returns, int n, double weight) {
    if (n <= 0) return 0.0;
    double peak = 0.0, equity = 0.0, max_dd = 0.0;
    for (int i = 0; i < n; i++) {
        equity += returns[i];
        if (equity > peak) peak = equity;
        double dd = peak - equity;
        if (dd > max_dd) max_dd = dd;
    }
    return -max_dd * weight;
}

    double sx=0,sy=0,sxx=0,syy=0,sxy=0;
    for(int i=0;i<n;i++){sx+=x[i];sy+=y[i];sxx+=x[i]*x[i];syy+=y[i]*y[i];sxy+=x[i]*y[i];}
    double cov=sxy-sx*sy/n, vx=sxx-sx*sx/n, vy=syy-sy*sy/n;
    return (vx>0&&vy>0)?cov/sqrt(vx*vy):0;
}
void pearson_matrix(double *m, const double *data, int rows, int cols) {
    for(int i=0;i<cols;i++)for(int j=0;j<cols;j++)
        m[i*cols+j]=(i==j)?1.0:pearson(data+i*rows,data+j*rows,rows);
}
