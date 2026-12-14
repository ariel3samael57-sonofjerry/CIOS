int is_numeric_literal(const char *s) {
  if (!s || !*s) return 0;
  int seen_dot = 0;
  while (*s) {
    if (*s == '.') { if (seen_dot) return 0; seen_dot = 1; }
    else if (*s < '0' || *s > '9') return 0;
    s++;
  }
  return 1;
}
