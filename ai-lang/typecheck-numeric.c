int typecheck_numeric(const char *s) {
  if (!s) return 0;
  while (*s) if (*s < '0' || *s > '9') return 0; else ++s;
  return 1;
}
