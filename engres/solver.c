/* Basic linear system solver with unit scaling.
 * Solves A * x = b for x, where A is an n x n matrix stored row-major.
 * All coefficients are assumed to be in the same unit; the result x
 * is scaled by the provided unit factor.
 * Returns 0 on success, -1 if the matrix is singular.
 */
int solve_linear(const double *A, const double *b, double *x, int n, double unit)
{
    if (n <= 0) return -1;
    // Create augmented matrix in a local buffer on the stack.
    // Max size limited to reasonable compile-time constant.
    if (n > 32) return -1; // limit to avoid large stack usage
    double aug[32][33];
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) {
            aug[i][j] = A[i * n + j];
        }
        aug[i][n] = b[i];
    }
    // Gaussian elimination with partial pivoting
    for (int col = 0; col < n; ++col) {
        // Find pivot
        int pivot = col;
        double maxval = aug[col][col] < 0 ? -aug[col][col] : aug[col][col];
        for (int row = col + 1; row < n; ++row) {
            double val = aug[row][col];
            if (val < 0) val = -val;
            if (val > maxval) {
                maxval = val;
                pivot = row;
            }
        }
        if (maxval == 0.0) return -1; // singular
        //
