#include <stdint.h>
static double ema(double p, double e, double a){return p*a+e*(1-a);}
double macd(double *px,int n,double af,double as,double ad){
  if(n<26)return 0;double ef=px[0],es=px[0],sig=0;
  for(int i=1;i<n;i++){ef=ema(px[i],ef,af);es=ema(px[i],es,as);}
  double mac=ef-es;sig=ema(mac,sig,ad);return mac-sig;}
