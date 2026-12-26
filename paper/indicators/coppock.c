#include <math.h>
static double wma(const double *x, int n, int len) {
  double s=0,w=0; for(int i=0;i<len;i++){double ww=len-i;s+=x[n-i]*ww;w+=ww;} return s/w;
}
double coppock(const double *close, int n) {
  if(n<14)return 0;
  double r14=(close[n]-close[n-14])/close[n-14]*100;
  double r11=(close[n]-close[n-11])/close[n-11]*100;
  static double roc[10]; roc[9]=r14+r11;
  for(int i=0;i<9;i++)roc[i]=roc[i+1];
  return wma(roc,9,10);
}
