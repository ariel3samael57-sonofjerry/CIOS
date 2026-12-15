int test_numeric_edge(void) {
  long a = 0x0;
  long b = 1e-3;
  long c = 0b0;
  return (a == 0) && (b == 0) && (c == 0);
}
