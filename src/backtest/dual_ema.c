static double ema(double p, double prev, double a){return a*p+(1-a)*prev;}
int backtest_ema_xover(const double *px, int n, double a1, double a2){
  if(n<3)return 0; double e1=px[0],e2=px[0]; int pos=0;
  for(int i=1;i<n;i++){e1=ema(px[i],e1,a1);e2=ema(px[i],e2,a2);
    if(e1>e2&&!pos)pos=1; else if(e1<e2&&pos)pos=0;}
  return pos;}
