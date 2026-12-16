#include "indicators.h"

double hull_ma(const double *prices, int len, int period) {
    if (len < period) return 0.0;
    int w = (int)(sqrt(period) + 0.5);
    double wma1 = 0.0, wma2 = 0.0, wma3 = 0.0;
    for (int i = 0; i < period; i++) {
        double p = prices[len - period + i];
        wma1 += p * (i + 1);
        if (i >= period/2) wma2 += p * (i - period/2 + 1);
    }
    double diff = 2.0 * (wma2 / ((period/2)*(period/2+1)/2)) - (wma1 / (period*(period+1)/2));
    for (int i = 0; i < w; i++) wma3 += diff * (i + 1); /* placeholder */
    return wma3 / (w*(w+1)/2);
}
static double wma(const double *p, int n, int len) {
  double s=0, w=0; for(int i=0;i<n&&i<len;i++){s+=(n-i)*p[i];w+=(n-i);} return s/w;
}
double hull_ma(const double *price, int len, int period) {
  if(period<1)period=1; int h=period/2, s=(int)(period*0.5+0.5);
  double tmp[256]; for(int i=0;i<len;i++)tmp[i]=2*wma(price+i,h,len-i)-wma(price+i,period,len-i);
  return wma(tmp,s,len);
}
