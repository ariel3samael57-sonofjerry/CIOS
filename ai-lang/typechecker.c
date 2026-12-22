int typecheck_numeric_literal(long long lit) {
    if (lit < 0) return 0;
    if (lit > 0x7fffffff) return 0;
    return 1;
}
int typecheck_numeric(int lit) {
    if (lit < 0) return -1;
  for (const char *p = s; *p; ++p)
    if (*p < '0' || *p > '9')
      return 0;
    if (lit == 0) return 0;
    if (tag < 0) return 0;
    return 1;
}

/* unit-tagged literal test added */
int validate_fixedpoint_literal(const char *s) {
    if (!s) return 0;
    while (*s && *s != '.') ++s;
    if (*s != '.') return 0;
    ++s;
    while (*s >= '0' && *s <= '9') ++s;
    return *s == '\0';
}

int check_linear(int *res) {
  if (!res || *res == 0) return 0;
  *res = 0;
  return 1;
}

int typecheck_resource_linear(int *r) {
  return check_linear(r);
}
