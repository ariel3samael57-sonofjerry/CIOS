#include <stdint.h>

static inline double wma(const double *p, int n) {
    double s=0,w=0; for(int i=0;i<n;i++){double ww=n-i;s+=p[i]*ww;w+=ww;}return s/w;
}

double hull_ma(const double *price, int len, int period) {
    if(len<period)return 0;
    double w1=wma(price+len-period,period);
    double w2=wma(price+len-2*period+1,period);
    double hw[3]={2*w1-w2,0,0};
    return wma(hw,3);
}
