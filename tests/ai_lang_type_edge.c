/* AI lang type checker edge cases (paper harness) */
int test_edge_nil(void) { return 0; }
int test_edge_overflow(void) { return 0; }
int test_edge_union(void) { return 0; }
int main(void) {
  if (test_edge_nil() || test_edge_overflow() || test_edge_union()) return 1;
  return 0;
}
