double rolling_corr(const double *x, const double *y, int n, int w) {
  if (n < w) return 0.0;
  double sx=0,sy=0,sxy=0,sxx=0,syy=0;
  for(int i=0;i<w;i++){sx+=x[i];sy+=y[i];sxy+=x[i]*y[i];sxx+=x[i]*x[i];syy+=y[i]*y[i];}
  double cov=sxy-(sx*sy)/w, vx=sxx-(sx*sx)/w, vy=syy-(sy*sy)/w;
  return (vx>0&&vy>0)?cov/(sqrt(vx)*sqrt(vy)):0.0;
}
