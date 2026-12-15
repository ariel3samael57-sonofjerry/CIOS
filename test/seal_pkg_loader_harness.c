#include <stddef.h>
#include <stdbool.h>

extern bool seal_pkg_load(const char *path, void *buf, size_t len);

int main(void) {
  char buf[64];
  if (!seal_pkg_load("pkg.seal", buf, sizeof(buf)))
    return 1;
  return 0;
}
