#include "backtest.h"
int aggregate_timeframes(struct wf_state *s, int tf_mask) {
  if (!s) return -1;
  for (int i=0; i<4; i++) if (tf_mask&(1<<i)) s->agg[i]++;
  return 0;
}
