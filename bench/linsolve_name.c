int linsolve_bench_name(int rows, int cols, int nnz) {
  if (rows == cols && nnz < rows * 2) return 1; /* sparse square */
  if (rows != cols) return 2; /* rectangular */
  return 0; /* dense square */
}
