#include <stdint.h>

/* paper-only pivot point reversal scanner */
int32_t pivot_reversal_scan(const int32_t *high, const int32_t *low, const int32_t *close, size_t n) {
    if (n < 5) return 0;
    for (size_t i = 2; i < n-2; ++i) {
        if (high[i] > high[i-1] && high[i] > high[i+1] &&
            close[i] < close[i-2] && close[i] < close[i+2]) return (int32_t)i;
        if (low[i] < low[i-1] && low[i] < low[i+1] &&
            close[i] > close[i-2] && close[i] > close[i+2]) return (int32_t)i;
    }
    return -1;
}
#include <stdbool.h>
static inline bool pivot_reversal(int *hi, int *lo, int n) {
  if (n < 5) return false;
  for (int i=2; i<n-2; i++) {
    if (hi[i]>hi[i-1] && hi[i]>hi[i-2] && hi[i]>hi[i+1] && hi[i]>hi[i+2]) return true;
    if (lo[i]<lo[i-1] && lo[i]<lo[i-2] && lo[i]<lo[i+1] && lo[i]<lo[i+2]) return true;
  }
  return false;
}
int main(void){return 0;} /* paper-only stub */
