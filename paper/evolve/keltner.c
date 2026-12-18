#include <math.h>
static double ema(double p, double e, double a){return a*p+(1-a)*e;}
int keltner_breakout(double *px,int n,double mult,int *sig){
  if(n<20)return 0;
  double e=px[0],tr=0,atr=0;
  for(int i=1;i<n;i++){
    double h=px[i]>px[i-1]?px[i]:px[i-1];
    double l=px[i]<px[i-1]?px[i]:px[i-1];
    tr=h-l; e=ema(px[i],e,2.0/21); atr=ema(tr,atr,1.0/14);
    if(i>19&&px[i]>e+atr*mult)*sig=1;
    else if(i>19&&px[i]<e-atr*mult)*sig=-1;
  }
  return *sig;
}
