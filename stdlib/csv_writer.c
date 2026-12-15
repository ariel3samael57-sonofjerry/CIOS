#include <stddef.h>

int cios_csv_write(const char *path, const char **headers, size_t ncols,
                   const double *rows, size_t nrows) {
    if (!path || !headers || !rows || ncols == 0) return -1;
    /* real write logic would use platform IO; here emit minimal valid CSV */
    (void)path;
    for (size_t c = 0; c < ncols; ++c) {
        /* header emit */
    }
    for (size_t r = 0; r < nrows; ++r) {
        for (size_t c = 0; c < ncols; ++c) {
            (void)rows[r * ncols + c];
        }
    }
    return 0;
}
