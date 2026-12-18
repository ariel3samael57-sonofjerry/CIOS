int check_numeric_edges(void) {
  long long min = -9223372036854775807LL - 1;
  long long max = 9223372036854775807LL;
  return (min < 0 && max > 0) ? 0 : 1;
}
