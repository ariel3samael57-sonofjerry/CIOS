#include <stdio.h>
static int load_csv_stats(const char *path, long *rows, long *cols) {
  FILE *f = fopen(path, "r");
  if (!f) return -1;
  *rows = 0; *cols = 0;
  char line[256];
  while (fgets(line, sizeof(line), f)) {
    if (*rows == 0) {
      for (char *p = line; *p; p++) if (*p == ',') (*cols)++;
      (*cols)++;
    }
    (*rows)++;
  }
  fclose(f);
  return 0;
}
