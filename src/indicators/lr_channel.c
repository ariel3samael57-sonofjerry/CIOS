double lr_channel(const double *x, int n, double *slope, double *intercept) {
  double sx=0,sy=0,sxx=0,sxy=0;
  for(int i=0;i<n;i++){sx+=i;sy+=x[i];sxx+=i*(double)i;sxy+=i*x[i];}
  double d=n*sxx-sx*sx;*slope=(n*sxy-sx*sy)/d;*intercept=(sy-*slope*sx)/n;
  return *slope;
}
