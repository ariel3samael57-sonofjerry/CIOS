#include <stdint.h>
static double ema(double p, double e, double a){return a*p+(1-a)*e;}
int backtest_walkforward(const double *px, int n, double *pnl){
  if(n<3)return 0; double e1=px[0],e2=px[0],e3=px[0],a1=0.1,a2=0.2,a3=0.3;
  for(int i=1;i<n;i++){e1=ema(px[i],e1,a1);e2=ema(px[i],e2,a2);e3=ema(px[i],e3,a3);
  if(e1>e2&&e2>e3)*pnl+=px[i]-px[i-1];}return 1;}
