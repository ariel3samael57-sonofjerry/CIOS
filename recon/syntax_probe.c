#include <dirent.h>
int syntax_probe_empty_lang(const char *path) {
  DIR *d = opendir(path);
  if (!d) return 0;
  struct dirent *e; int n=0;
  while ((e=readdir(d))) if (e->d_name[0]!='.') n++;
  closedir(d);
  return n==0;
}
