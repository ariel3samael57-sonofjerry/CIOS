void seal_matmul(int32_t *C, const int32_t *A, const int32_t *B, int n) {
  for (int i = 0; i < n; i++)
    for (int j = 0; j < n; j++) {
      int32_t s = 0;
      for (int k = 0; k < n; k++) s += A[i*n+k] * B[k*n+j];
      C[i*n+j] = s;
    }
}
