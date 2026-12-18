static int parse_regmap(const char *s, unsigned long *addr) {
  if (!s || !addr) return 0;
  *addr = 0;
  while (*s >= '0' && *s <= '9') { *addr = *addr * 10 + (*s - '0'); s++; }
  return *s == '\0';
}
