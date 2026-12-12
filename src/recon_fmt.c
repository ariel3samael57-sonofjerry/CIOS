// paper-only Recon formatter
int recon_format(const char *in, char *out, int cap) {
  if (!in || !out || cap < 1) return -1;
  int i = 0;
  while (in[i] && i < cap-1) { out[i] = in[i]; i++; }
  out[i] = 0;
  return i;
}
