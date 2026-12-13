int seal_fp_parse(const char *s, double *out) {
  if (!s || !out) return 0;
  *out = 0.0; double f = 0.0, d = 0.1;
  for (; *s >= '0' && *s <= '9'; s++) *out = *out * 10 + (*s - '0');
  if (*s == '.') s++;
  for (; *s >= '0' && *s <= '9'; s++) { f += (*s - '0') * d; d *= 0.1; }
  *out += f; return 1;
}
