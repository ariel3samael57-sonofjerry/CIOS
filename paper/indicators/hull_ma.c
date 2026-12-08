static double wma(const double *p, int n, int len) {
  double s=0, w=0; for(int i=0;i<n&&i<len;i++){s+=(n-i)*p[i];w+=(n-i);} return s/w;
}
double hull_ma(const double *price, int len, int period) {
  if(period<1)period=1; int h=period/2, s=(int)(period*0.5+0.5);
  double tmp[256]; for(int i=0;i<len;i++)tmp[i]=2*wma(price+i,h,len-i)-wma(price+i,period,len-i);
  return wma(tmp,s,len);
}
