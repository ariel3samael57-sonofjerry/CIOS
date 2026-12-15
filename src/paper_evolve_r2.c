#include <math.h>
static double r2_filter(const double *x, const double *y, int n) {
  if (n < 2) return 0.0;
  double sx=0,sy=0,sxx=0,syy=0,sxy=0;
  for (int i=0;i<n;i++) { sx+=x[i]; sy+=y[i]; sxx+=x[i]*x[i]; syy+=y[i]*y[i]; sxy+=x[i]*y[i]; }
  double den = n*sxx - sx*sx;
  if (den == 0.0) return 0.0;
  double b = (n*sxy - sx*sy) / den;
  double a = (sy - b*sx) / n;
  double ss_res=0,ss_tot=0; double ymean = sy/n;
  for (int i=0;i<n;i++) { double f=a+b*x[i]; ss_res+=(y[i]-f)*(y[i]-f); ss_tot+=(y[i]-ymean)*(y[i]-ymean); }
  return ss_tot>0 ? 1.0 - ss_res/ss_tot : 0.0;
}
