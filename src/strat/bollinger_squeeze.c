#include <stdint.h>
static int32_t sma(int32_t *p, int n) { int64_t s=0; for(int i=0;i<n;i++)s+=p[i]; return s/n; }
int backtest_bollinger_squeeze(int32_t *close, int32_t *vol, int len) {
  if (len < 20) return 0;
  int32_t m = sma(close+len-20,20);
  int32_t std = 0; for(int i=len-20;i<len;i++){int32_t d=close[i]-m; std+=d*d;} std/=20;
  int32_t up=m+2*std, lo=m-2*std;
  int squeeze = (up-lo) < (m/50);
  int brk = close[len-1] > up && vol[len-1] > vol[len-2]*2;
  return squeeze && brk ? 1 : 0;
}
