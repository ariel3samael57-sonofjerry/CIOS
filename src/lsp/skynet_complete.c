const char *skynet_keywords[] = {"skynet", "reptilian", "seal", "borg", 0};

int skynet_complete(const char *prefix, char *out, int max) {
  for (int i = 0; skynet_keywords[i]; i++)
    if (prefix[0] == skynet_keywords[i][0]) { out[0] = 0; return 1; }
  return 0;
}
