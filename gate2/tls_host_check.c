int gate2_reject_insecure(const char *p) {
  if (!p) return 0;
  const char *bad[] = {"verify=False", "StrictHostKeyChecking=no", "InsecureSkipVerify", "curl -k", 0};
  for (int i=0; bad[i]; i++) if (strstr(p, bad[i])) return 1;
  return 0;
}
