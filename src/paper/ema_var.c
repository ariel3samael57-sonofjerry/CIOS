#include <stdint.h>
static double triple_ema(double *p, size_t n, double a) {
    double e1=0,e2=0,e3=0; for(size_t i=0;i<n;i++){e1=a*p[i]+(1-a)*e1;e2=a*e1+(1-a)*e2;e3=a*e2+(1-a)*e3;} return e3;
}
double mc_var_ema(double *prices, size_t n, size_t trials, double alpha) {
    double sum=0,sum2=0; for(size_t t=0;t<trials;t++){ double v=triple_ema(prices,n,alpha); sum+=v; sum2+=v*v; } double m=sum/trials; return sum2/trials - m*m;
}
