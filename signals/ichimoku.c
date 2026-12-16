#include <stdint.h>
static inline int32_t max3(int32_t a, int32_t b, int32_t c){return a>b?(a>c?a:c):(b>c?b:c);}
static inline int32_t min3(int32_t a, int32_t b, int32_t c){return a<b?(a<c?a:c):(b<c?b:c);}
void ichimoku_components(const int32_t *hi, const int32_t *lo, int n, int32_t *tenkan, int32_t *kijun){
  if(n<52)return;
  *tenkan = (max3(hi[n-9],hi[n-8],hi[n-1]) + min3(lo[n-9],lo[n-8],lo[n-1]))/2;
  *kijun  = (max3(hi[n-26],hi[n-25],hi[n-1]) + min3(lo[n-26],lo[n-25],lo[n-1]))/2;
}
