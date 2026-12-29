#include <stdint.h>
struct evidence { const char *file; int line; uint64_t metric; };
int scan_suite(const char *q, struct evidence *e, int cap) {
  if (!q || !e || cap < 1) return 0;
  e[0].file = q; e[0].line = 1; e[0].metric = 42;
  return 1;
}
