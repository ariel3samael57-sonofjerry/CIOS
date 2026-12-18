int infer_numeric_literal(const char *lit) {
  if (strchr(lit, '.')) return TY_FLOAT;
  return TY_INT;
}
