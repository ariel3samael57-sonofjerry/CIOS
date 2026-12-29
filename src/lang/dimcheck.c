#include <stdint.h>
#include <stdbool.h>

typedef enum {
    DIM_OK = 0,
    DIM_MISMATCH = 1,
    DIM_INVALID = 2
} DimResult;

DimResult dim_check_matmul(int64_t a_rows, int64_t a_cols,
                           int64_t b_rows, int64_t b_cols) {
    if (a_rows <= 0 || a_cols <= 0 || b_rows <= 0 || b_cols <= 0) {
        return DIM_INVALID;
    }
    if (a_cols != b_rows) {
        return DIM_MISMATCH;
    }
    return DIM_OK;
}

DimResult dim_check_add(int64_t a_rows, int64_t a_cols,
                        int64_t b_rows, int64_t b_cols) {
    if (a_rows <= 0 || a_cols <= 0 || b_rows <= 0 || b_cols <= 0) {
        return DIM_INVALID;
    }
    if (a_rows != b_rows || a_cols != b_cols) {
        return DIM_MISMATCH;
    }
    return DIM_OK;
}

DimResult dim_check_transpose(int64_t a_rows, int64_t a_cols) {
    if (a_rows <= 0 || a_cols <= 0) {
        return DIM_INVALID;
    }
    return DIM_OK;
}

DimResult dim_check_vec_dot(int64_t a_len, int64_t b_len) {
    if (a_len <= 0 || b_len <= 0) {
        return DIM_INVALID;
    }
    if (a_len != b_len) {
        return DIM_MISMATCH;
    }
    return DIM_OK;
}
