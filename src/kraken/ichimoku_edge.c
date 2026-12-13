#include <stddef.h>
int ichimoku_edge(int len) {
  if (len < 52) return -1;
  if (len == 0) return -2;
  return 0;
}
