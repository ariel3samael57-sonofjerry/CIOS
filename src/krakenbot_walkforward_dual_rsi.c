#include <stdint.h>
static int dual_rsi_filter(int64_t closes[], size_t n, int p1, int p2) {
  if (n < (size_t)(p2+1)) return 0;
  int64_t sum1=0, sum2=0; for(size_t i=n-p1;i<n;i++) sum1+=closes[i]; 
  for(size_t i=n-p2;i<n;i++) sum2+=closes[i];
  int64_t rsi1 = 100 - (100*100)/(1+(sum1*100)/p1); 
  int64_t rsi2 = 100 - (100*100)/(1+(sum2*100)/p2);
  return (rsi1>rsi2 && rsi2>30 && rsi2<70) ? 1 : 0;
}
int walkforward_backtest(int64_t *closes, size_t len, int p1, int p2) {
  size_t wins=0; for(size_t w=0;w+ p2 <len;w+=p2/2) 
    if(dual_rsi_filter(closes+w,p2,p1,p2)) wins++;
  return (int)((wins*100)/(len/p2));
}
