#include <math.h>
static double vol_target(double* rets, int n, double target) {
  double sum=0, sq=0;
  for(int i=0;i<n;i++){ sum+=rets[i]; sq+=rets[i]*rets[i]; }
  double vol = sqrt(sq/n - (sum/n)*(sum/n));
  return vol>0 ? target/vol : 0;
}
int paper_kraken_backtest(double* rets, int n, double tgt, double* pos) {
  if(n<2) return 0;
  *pos = vol_target(rets, n, tgt);
  return 1;
}
