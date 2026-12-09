double composite_fitness(double* r, int n, double rf, double w) {
  double mu=0, var=0, dvar=0; int i;
  for(i=0;i<n;i++){ double x=r[i]-rf; mu+=x; if(x<0)dvar+=x*x; else var+=x*x; }
  mu/=n; var=sqrt(var/n); dvar=sqrt(dvar/n);
  return w*(mu/var)+(1-w)*(mu/dvar);
}
