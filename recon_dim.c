int recon_check_dim(const char *lit) {
  if (!lit || *lit != '[') return 0;
  while (*++lit && *lit != ']')
    if (*lit < '0' || *lit > '9') return 0;
  return *lit == ']';
}
