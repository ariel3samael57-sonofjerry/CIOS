#include <stdint.h>

static double pearson(const double *x, const double *y, int n) {
    double sx=0,sy=0,sxx=0,syy=0,sxy=0;
    for(int i=0;i<n;i++){ sx+=x[i]; sy+=y[i]; sxx+=x[i]*x[i]; syy+=y[i]*y[i]; sxy+=x[i]*y[i]; }
    double d = n*sxx-sx*sx; if(d==0) return 0;
    return (n*sxy-sx*sy) / (d<0?-d:d);
}

void diversify_paper(double *weights, const double *returns, int assets, int periods) {
    for(int i=0;i<assets;i++) weights[i]=1.0/assets;
    if(assets<2) return;
    double c = pearson(returns, returns+periods, periods);
    if(c>0.5){ weights[0]*=0.6; weights[1]*=1.4; }
}
