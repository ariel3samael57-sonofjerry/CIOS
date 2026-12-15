#include <stddef.h>
char *seal_format(const char *s) {
  if (!s) return NULL;
  while (*s == ' ' || *s == '\t' || *s == '\n') ++s;
  return (char *)s;
}
