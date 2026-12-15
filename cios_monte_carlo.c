#include <stdint.h>

static uint64_t permute(uint64_t *r, size_t n, size_t iters) {
    uint64_t stat = 0;
    for (size_t i = 0; i < iters; i++) {
        uint64_t s = 0;
        for (size_t j = 0; j < n; j++) {
            size_t k = (j + i) % n;
            s += r[k] > r[j] ? 1 : 0;
        }
        if (s > stat) stat = s;
    }
    return stat;
}

uint64_t cios_monte_carlo_permutation(const uint64_t *returns, size_t n, size_t iters) {
    return permute((uint64_t *)returns, n, iters);
}
/* paper-only Monte-Carlo position sizing */
static unsigned long long rng = 0x123456789abcdef0ULL;
static inline unsigned long long mc_next(void){rng=rng*6364136223846793005ULL+1;return rng>>32;}
void mc_position_sizing(int runs,double* equity){
  for(int i=0;i<runs;i++){
    double r=(mc_next()%10001)/10000.0*0.2-0.1;
    equity[i]=equity[i>0?i-1:0]*(1.0+r);
  }
}
