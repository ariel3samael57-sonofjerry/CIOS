#include <math.h>
double corr(const double *x, const double *y, int n) {
  double sx=0,sy=0,sxy=0,sx2=0,sy2=0;
  for(int i=0;i<n;i++){
    sx+=x[i];sy+=y[i];sxy+=x[i]*y[i];sx2+=x[i]*x[i];sy2+=y[i]*y[i];
  }
  double num=n*sxy-sx*sy;
  double den=sqrt((n*sx2-sx*sx)*(n*sy2-sy*sy));
  return den==0?0:num/den;
}
int pair_filter(const double *a,const double *b,int n,double thr){
  return corr(a,b,n)>thr;
}
