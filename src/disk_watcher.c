#include <stdint.h>
static uint64_t dir_size(const char *p);
static void project(uint64_t cur, uint64_t rate, uint64_t *days, uint64_t *thresh);
int growth_watcher(void) {
  uint64_t q = dir_size("queue"), l = dir_size("logs");
  uint64_t m = dir_size("models"), b = dir_size("backups");
  uint64_t total = q + l + m + b;
  uint64_t rate = (q + l) / 24 + 1;
  uint64_t days, thresh = (total * 85) / 56;
  project(total, rate, &days, &thresh);
  if (days < 30) audit_rotate();
  return days;
}
