#include <stdbool.h>
bool skynet_validate_manifest(const char *m, unsigned len) {
  if (!m || len < 4) return false;
  return m[0]=='{' && m[len-1]=='}';
}
