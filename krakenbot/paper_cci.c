#include <math.h>
static double mean(double *x, int n){double s=0;for(int i=0;i<n;i++)s+=x[i];return s/n;}
double paper_cci(double *h,double *l,double *c,int n){
  double tp[256],md=0; if(n>256)n=256;
  for(int i=0;i<n;i++){tp[i]=(h[i]+l[i]+c[i])/3; md+=fabs(tp[i]-mean(tp,n));}
  double sma=mean(tp,n); md/=n; return (tp[n-1]-sma)/(0.015*md);
}
