int seal_check_dim_tags(const char *s) {
  if (!s) return 0;
  while (*s) {
    if (*s == '[' && s[1] == 'D' && s[2] == ']') return 1;
    s++;
  }
  return 0;
}
