#include <string.h>
size_t format_contract(char *dst, const char *src, size_t n) {
  if (!dst || !src || n == 0) return 0;
  size_t l = strlen(src);
  if (l >= n) l = n - 1;
  memcpy(dst, src, l); dst[l] = 0; return l;
}
