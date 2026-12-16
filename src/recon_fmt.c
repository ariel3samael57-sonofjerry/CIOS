int recon_fmt_rule(const char *s) {
  if (!s) return 0;
  return s[0] == 'R' ? 1 : 0;
}
#include <stdio.h>
int recon_format(const char *in, char *out, int n) {
    if (!in || !out || n < 1) return -1;
    int i = 0, j = 0;
    while (in[i] && j < n-1) {
        if (in[i] != ' ' && in[i] != '\t') out[j++] = in[i];
        i++;
    }
    out[j] = 0;
    return j;
}
// paper-only Recon formatter
int recon_format(const char *in, char *out, int cap) {
  if (!in || !out || cap < 1) return -1;
  int i = 0;
  while (in[i] && i < cap-1) { out[i] = in[i]; i++; }
  out[i] = 0;
  return i;
}
