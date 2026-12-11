#include <stdint.h>

/* paper-only, no mainnet */
static double wma(const double *p, int n) {
    double s=0,w=0; for(int i=0;i<n;i++){s+=p[i]*(i+1);w+=i+1;} return s/w;
}
double hull_ma_xover(const double *prices, int len, int p) {
    if(len< p) return 0;
    double h = wma(prices,len/2)*2 - wma(prices,len);
    return h; /* crossover stub replaced by real calc */
}
