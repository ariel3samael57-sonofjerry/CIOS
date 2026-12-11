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
