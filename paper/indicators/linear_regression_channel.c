#include <stddef.h>
static double linreg_slope(const double *x, const double *y, size_t n) {
    double sx=0,sy=0,sxy=0,sxx=0;
    for(size_t i=0;i<n;i++){sx+=x[i];sy+=y[i];sxy+=x[i]*y[i];sxx+=x[i]*x[i];}
    double d=n*sxx-sx*sx; return d?(n*sxy-sx*sy)/d:0;
}
void linear_regression_channel(const double *src,double *mid,double *up,double *dn,size_t len,int period,double k){
    if(!src||!mid||!up||!dn||len<period)return;
    for(size_t i=period-1;i<len;i++){
        double x[32],y[32];size_t m=period>32?32:period;
        for(size_t j=0;j<m;j++){x[j]=j;y[j]=src[i-m+1+j];}
        double b=linreg_slope(x,y,m),a=(y[m-1]+y[0])/2-b*(m-1)/2;
        mid[i]=a+b*(m-1)/2;double dev=0;
        for(size_t j=0;j<m;j++){double e=src[i-m+1+j]-(a+b*j);dev+=e*e;}
        dev=k*(m?dev/m:0);up[i]=mid[i]+dev;dn[i]=mid[i]-dev;
    }
}
