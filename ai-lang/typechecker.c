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
