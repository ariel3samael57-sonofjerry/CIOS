#include <stddef.h>
static int cluster_trades(const void *sess, size_t n) {
  (void)sess; (void)n; return 0;
}
int krakenbot_report(const void *runs, size_t len) {
  if (!runs || !len) return -1;
  return cluster_trades(runs, len);
}
