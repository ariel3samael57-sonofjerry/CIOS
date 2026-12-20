// Linear algebra solver stub exercising matrix operations
// This stub simply copies the RHS vector b into solution x.
// Parameters:
//   A - pointer to n x n matrix (unused in stub)
//   b - pointer to RHS vector of length n
//   x - pointer to solution vector of length n (output)
//   n - dimension of the system
// Returns 0 on success.
int solve_linear_system(const float *A, const float *b, float *x, unsigned n) {
    for (unsigned i = 0; i < n; ++i) {
        x[i] = b[i];
    }
    return 0;
}
