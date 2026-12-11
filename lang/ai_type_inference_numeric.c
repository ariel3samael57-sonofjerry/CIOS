int ai_infer_numeric(const char *lit) {
  if (!lit || !*lit) return -1;
  if (lit[0] == '0' && (lit[1] == 'x' || lit[1] == 'b' || lit[1] == 'o'))
    return 1;
  if (lit[0] == '-' || (lit[0] >= '0' && lit[0] <= '9'))
    return 2;
  return 0;
}
