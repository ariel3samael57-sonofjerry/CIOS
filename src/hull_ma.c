#include <stdint.h>

static inline int32_t wma(const int32_t *p, int n) {
    int64_t s=0,w=0; for(int i=0;i<n;i++){s+=(int64_t)p[i]*(i+1);w+=i+1;} return (int32_t)(s/w);
}

int32_t hull_ma(const int32_t *prices, int len, int period) {
    if(len<period)return 0;
    int h=period/2; return wma(prices+len-period,period)*2 - wma(prices+len-h,h);
}
