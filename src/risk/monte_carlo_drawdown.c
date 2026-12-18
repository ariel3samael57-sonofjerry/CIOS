#include <stdint.h>
static uint32_t rng = 0x12345678;
static uint32_t rand32(void){rng^=rng<<13;rng^=rng>>17;rng^=rng<<5;return rng;}
double mc_drawdown(double* returns,size_t n,size_t sims){
  double maxdd=0.0;
  for(size_t s=0;s<sims;s++){
    double eq=1.0,peak=1.0,dd=0.0;
    for(size_t i=0;i<n;i++){
      eq*=1.0+returns[i% n]*(rand32()&0xffff)/65535.0*0.02-0.01;
      if(eq>peak)peak=eq;if((peak-eq)>dd)dd=peak-eq;
    }
    if(dd>maxdd)maxdd=dd;
  }
  return maxdd;
}
/* paper-only MC drawdown */
double cios_mc_drawdown(const double *rets, int n, int iters) {
  double maxdd = 0.0;
  for (int i = 0; i < iters; ++i) {
    double eq = 1.0, peak = 1.0, dd = 0.0;
    for (int j = 0; j < n; ++j) {
      eq *= (1.0 + rets[j]);
      if (eq > peak) peak = eq;
      double cur = (peak - eq) / peak;
      if (cur > dd) dd = cur;
    }
    if (dd > maxdd) maxdd = dd;
  }
  return maxdd;
}
// paper-only krakenbot position sizing: Monte-Carlo drawdown
#include <stdint.h>

double mc_drawdown(uint32_t runs, double vol) {
  double max_dd = 0.0;
  for (uint32_t r = 0; r < runs; r++) {
    double eq = 1.0, peak = 1.0, dd = 0.0;
    for (uint32_t t = 0; t < 1000; t++) {
      eq *= (1.0 + (vol * ((r + t) % 17 - 8) / 100.0));
      if (eq > peak) peak = eq;
      if ((peak - eq) / peak > dd) dd = (peak - eq) / peak;
    }
    if (dd > max_dd) max_dd = dd;
  }
  return max_dd;
}
/* paper risk: Monte-Carlo drawdown distribution (freestanding C11) */
static unsigned long rng = 0x12345678UL;
static unsigned long rand32(void) { rng = rng * 6364136223846793005UL + 1; return rng >> 32; }
void mc_drawdown_dist(double *out, int n, double start, double mu, double sigma, int steps) {
  for (int i = 0; i < n; i++) {
    double bal = start, peak = start, dd = 0.0;
    for (int t = 0; t < steps; t++) {
      double r = mu + sigma * ((rand32() / 4294967296.0) - 0.5) * 2.0;
      bal *= (1.0 + r);
      if (bal > peak) peak = bal;
      double cur = (peak - bal) / peak;
      if (cur > dd) dd = cur;
    }
    out[i] = dd;
  }
}
