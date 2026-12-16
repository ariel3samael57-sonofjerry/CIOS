#include <stdint.h>
static double ema(double p, double a, double v){return p*a+v*(1-a);}
void elder_ray(const double *h,const double *l,const double *c,int n,double a,double *bull,double *bear){
  if(n<1)return; double e=c[0];
  for(int i=0;i<n;i++){e=ema(e,a,c[i]); bull[i]=h[i]-e; bear[i]=l[i]-e;}
}
