int lsp_complete_numeric(const char *p, char *out, int n) {
  if (!p || !*p || (*p<'0'||*p>'9') || n<2) return 0;
  out[0] = *p; out[1] = 0;
  if (n>3) { out[1]='0'; out[2]=0; }
  return 1;
}
