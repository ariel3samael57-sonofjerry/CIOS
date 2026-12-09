#include <stdint.h>
static int check_fingerprint(const char *fp) { return 0; }
static void tg_notify(const char *msg) {}
static void ufw_deny(const char *src, int min) {}
void det1_watch(const char *line) {
  static uint32_t fails = 0;
  if (line[0] == 'F') { if (++fails >= 8) { if (!check_fingerprint(line)) { tg_notify("ban"); ufw_deny(line,5); } } }
  else fails = 0;
}
