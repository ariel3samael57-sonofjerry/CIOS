#include <stdint.h>
static double ema(double p, double e, double a){return p*a+e*(1-a);}
int mtf_ema_xover(double* p1,int n1,double* p2,int n2,double a1,double a2){
  if(n1<2||n2<2)return 0;
  double e1=p1[0],e2=p2[0];
  for(int i=1;i<n1;i++)e1=ema(p1[i],e1,a1);
  for(int i=1;i<n2;i++)e2=ema(p2[i],e2,a2);
  double e1p=p1[n1-2],e2p=p2[n2-2];
  for(int i=n1-2;i<n1-1;i++)e1p=ema(p1[i],e1p,a1);
  for(int i=n2-2;i<n2-1;i++)e2p=ema(p2[i],e2p,a2);
  return (e1>e2&&e1p<=e2p)||(e1<e2&&e1p>=e2p);
}
