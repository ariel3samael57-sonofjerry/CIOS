#include <math.h>
static double wma(const double *p, int n, int len) {
  double s=0,w=0; for(int i=0;i<n&&i<len;i++){s+=p[i]*(n-i);w+=(n-i);} return s/w;
}
double hull_ma(const double *price, int len, int period) {
  if(period<2)period=2; int h=(int)sqrt(period);
  double tmp[256]; for(int i=0;i<len;i++)tmp[i]=2*wma(price+i,period/2,len-i)-wma(price+i,period,len-i);
  return wma(tmp,h,len);
}
int hull_cross(const double *price, int len, int fast, int slow) {
  if(len<slow)return 0;
  double f=hull_ma(price,len,fast),s=hull_ma(price,len,slow);
  double fp=hull_ma(price+1,len-1,fast),sp=hull_ma(price+1,len-1,slow);
  return (fp<=sp&&f>s)?1:(fp>=sp&&f<s)?-1:0;
}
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
