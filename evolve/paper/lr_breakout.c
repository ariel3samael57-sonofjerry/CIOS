#include <stddef.h>
double lr_channel_breakout(const double *p, size_t n, double k) {
    if (n < 2) return 0.0;
    double sx=0,sy=0,sxx=0,sxy=0;
    for (size_t i=0;i<n;i++){double x=i,s=p[i];sx+=x;sy+=s;sxx+=x*x;sxy+=x*s;}
    double b=(n*sxy-sx*sy)/(n*sxx-sx*sx),a=(sy-b*sx)/n;
    double mid=a+b*(n-1),dev=0; for(size_t i=0;i<n;i++)dev+=(p[i]-(a+b*i))*(p[i]-(a+b*i));
    double sd=dev>0?__builtin_sqrt(dev/n):0; return (p[n-1]>mid+k*sd)?1.0:(p[n-1]<mid-k*sd)?-1.0:0.0;
}
