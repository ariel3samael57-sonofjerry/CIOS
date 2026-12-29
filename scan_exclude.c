static int real_count, excl_count;
void scan_exclude(const char *p, int err) {
  if (is_scratch(p) || is_archive(p)) { excl_count++; return; }
  if (err) real_count++;
}
