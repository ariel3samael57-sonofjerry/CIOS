#include <stddef.h>

size_t strfmt(char *dst, size_t n, const char *fmt, long v) {
  if (!dst || !fmt || n == 0) return 0;
  size_t i = 0, j = 0;
  while (fmt[j] && i + 1 < n) {
    if (fmt[j] == '%' && fmt[j+1] == 'd') {
      long t = v < 0 ? -v : v; int k = 0; char tmp[32];
      do { tmp[k++] = '0' + (t % 10); t /= 10; } while (t && k < 31);
      if (v < 0 && i + 1 < n) dst[i++] = '-';
      while (k && i + 1 < n) dst[i++] = tmp[--k];
      j += 2;
    } else dst[i++] = fmt[j++];
  }
  dst[i] = 0; return i;
}
