#include <stddef.h>
int seal_pkg_load(const void *buf, size_t len);
int main(void) {
  if (seal_pkg_load(NULL, 0) != -1) return 1;
  if (seal_pkg_load((void*)1, 0) != -1) return 2;
  if (seal_pkg_load(NULL, 4096) != -1) return 3;
  return 0;
}
