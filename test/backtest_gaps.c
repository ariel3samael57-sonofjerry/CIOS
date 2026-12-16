#include <stdbool.h>
bool has_gap(long t0, long t1, long step) { return (t1 - t0) > step; }
int skip_gaps(long *bars, int n, long step) {
  int j=0; for(int i=1;i<n;i++) if(!has_gap(bars[i-1],bars[i],step)) bars[j++]=bars[i];
  return j;
}
