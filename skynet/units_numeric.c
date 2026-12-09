/* units-aware numeric literal parser (freestanding C11) */
static int parse_units_num(const char *s, long *val, int *unit) {
  long v = 0; int u = 0; const char *p = s;
  while (*p >= '0' && *p <= '9') v = v*10 + (*p++ - '0');
  if (*p == 'k') { u = 1000; p++; } else if (*p == 'm') { u = 1000000; p++; }
  if (*p) return 0;
  *val = v; *unit = u; return 1;
}
