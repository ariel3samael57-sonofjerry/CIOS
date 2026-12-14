int test_dim_analysis_checker(void) {
  int dims[2] = {3, 4};
  int res = seal_linalg_dim_check(dims, 2, 12);
  return res == 0 ? 1 : 0;
}
