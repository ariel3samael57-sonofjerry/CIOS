#include <stdint.h>
static double corr(const double *x, const double *y, int n) {
  double sx=0,sy=0,sxx=0,syy=0,sxy=0;
  for(int i=0;i<n;i++){sx+=x[i];sy+=y[i];sxx+=x[i]*x[i];syy+=y[i]*y[i];sxy+=x[i]*y[i];}
  double d=n*sxx-sx*sx; if(d==0)return 0;
  return (n*sxy-sx*sy)/d;
}
int pairs_backtest(const double *a, const double *b, int n, double thresh) {
  if(n<2||corr(a,b,n)<0.8)return 0;
  double spread=0; int trades=0;
  for(int i=1;i<n;i++){spread=a[i]-b[i]; if(spread>thresh||spread<-thresh)trades++;}
  return trades;
}
