#include <stdint.h>
static double wma(const double *p, int n, int len) {
    double num=0, den=0; int start=len-n; if(start<0)start=0;
    for(int i=0;i<n && start+i<len;i++){double w=i+1; num+=p[start+i]*w; den+=w;}
    return den?num/den:0;
}
double hull_ma(const double *price, int len, int period) {
    if(period<2||len<period)return 0;
    int h=(int)(period/2.0+0.5), s=(int)(period*0.5+0.5);
    double w1=wma(price,len,h), w2=wma(price,len,period);
    double tmp[2]={2*w1-w2,2*w1-w2};
    return wma(tmp,2,s);
}
#include <stdint.h>

static inline int32_t wma(const int32_t *p, int n) {
    int64_t s=0,w=0; for(int i=0;i<n;i++){s+=(int64_t)p[i]*(i+1);w+=i+1;} return (int32_t)(s/w);
}

int32_t hull_ma(const int32_t *prices, int len, int period) {
    if(len<period)return 0;
    int h=period/2; return wma(prices+len-period,period)*2 - wma(prices+len-h,h);
}
